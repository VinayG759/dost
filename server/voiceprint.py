"""Owner voice (decision 17): Dost answers only its owner's voice.

A "voiceprint" is a list of 256 numbers that describes how a person sounds
(not what they say). WeSpeaker, a small open-source model, turns any stretch
of speech into one. Two clips of the same person give voiceprints that point
the same way; cosine similarity measures that (1.0 = identical, around 0 =
unrelated).

- enrol(): about 15 s of the owner speaking -> one voiceprint, saved per
  profile under private/ (git-ignored).
- OwnerVoice.score(): how close a new utterance is to the owner.
- OwnerFilter (a pipeline step before the wake filter) buffers each utterance
  between the user's VAD start and stop, scores it, and drops or passes its
  transcript.

Model path, threshold and timings come from settings.toml (decision 30).
"""

import asyncio
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime
from loguru import logger

from pipecat.frames.frames import (
    Frame,
    InputAudioRawFrame,
    InterimTranscriptionFrame,
    TranscriptionFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

RATE = 16000  # the model was trained on 16 kHz audio


# --- features: Kaldi-style 80-band log mel filterbank, as WeSpeaker expects ---

def _mel(f):
    return 1127.0 * np.log(1.0 + f / 700.0)


def _mel_banks(n_mels=80, n_fft=512, rate=RATE, low=20.0):
    high = rate / 2
    lo, hi = _mel(low), _mel(high)
    edges = lo + np.arange(n_mels + 2) * (hi - lo) / (n_mels + 1)
    bins = _mel(np.arange(n_fft // 2) * rate / n_fft)
    left, centre, right = edges[:-2, None], edges[1:-1, None], edges[2:, None]
    up = (bins - left) / (centre - left)
    down = (right - bins) / (right - centre)
    return np.maximum(0.0, np.minimum(up, down))  # (n_mels, n_fft/2)


_BANKS = _mel_banks()
_WINDOW = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(400) / 399)) ** 0.85  # "povey"


def fbank(samples: np.ndarray) -> np.ndarray:
    """samples: float in [-1, 1] at 16 kHz -> (frames, 80), mean-normalised."""
    x = samples.astype(np.float64) * 32768.0
    if len(x) < 400:
        return np.zeros((0, 80), dtype=np.float32)
    n = 1 + (len(x) - 400) // 160  # 25 ms frames every 10 ms
    frames = np.lib.stride_tricks.sliding_window_view(x, 400)[::160][:n].copy()
    frames -= frames.mean(axis=1, keepdims=True)
    frames[:, 1:] -= 0.97 * frames[:, :-1]
    frames[:, 0] -= 0.97 * frames[:, 0]
    frames *= _WINDOW
    power = np.abs(np.fft.rfft(frames, n=512)) ** 2
    feats = np.log(np.maximum(power[:, :256] @ _BANKS.T, np.finfo(np.float32).eps))
    return (feats - feats.mean(axis=0)).astype(np.float32)


# --- the model ---

class Embedder:
    def __init__(self, model_path: Path):
        opts = onnxruntime.SessionOptions()
        opts.intra_op_num_threads = 1
        self.session = onnxruntime.InferenceSession(str(model_path), opts,
                                                    providers=["CPUExecutionProvider"])

    def embed(self, samples: np.ndarray) -> np.ndarray | None:
        feats = fbank(samples)
        if len(feats) < 10:
            return None
        emb = self.session.run(None, {"feats": feats[None]})[0][0]
        return emb / np.linalg.norm(emb)


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def pcm16_to_float(pcm: bytes) -> np.ndarray:
    return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0


# --- the owner's voiceprint, one file per profile ---

class OwnerVoice:
    def __init__(self, path: Path, embedder: Embedder | None, threshold: float):
        self.path, self.embedder, self.threshold = Path(path), embedder, threshold
        self.print = self._load()

    def _load(self):
        if not self.path.exists():
            return None
        return np.asarray(json.loads(self.path.read_text(encoding="utf-8"))["voiceprint"],
                          dtype=np.float32)

    @property
    def enrolled(self) -> bool:
        return self.print is not None

    def enrol(self, samples: np.ndarray, min_secs: float) -> dict:
        secs = len(samples) / RATE
        if secs < min_secs:
            raise ValueError(f"need at least {min_secs:.0f} s of speech, got {secs:.1f} s")
        emb = self.embedder.embed(samples)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"voiceprint": emb.tolist(), "seconds": round(secs, 1),
                                         "enrolled_at": time.strftime("%Y-%m-%dT%H:%M:%S")}),
                             encoding="utf-8")
        self.print = emb
        logger.info(f"VOICE enrolled from {secs:.1f} s -> {self.path.name}")
        return {"enrolled": True, "seconds": round(secs, 1)}

    def forget(self):
        self.path.unlink(missing_ok=True)
        self.print = None
        logger.info(f"VOICE voiceprint removed ({self.path.name})")

    def score(self, samples: np.ndarray) -> float | None:
        emb = self.embedder.embed(samples)
        return None if emb is None else cosine(emb, self.print)


# --- the pipeline step ---

def speech_only(samples: np.ndarray, frame: int = 480, rel: float = 0.1,
                floor: float = 0.005) -> np.ndarray:
    """Drops the quiet 30 ms frames (silence, pauses) so the voiceprint and the
    length check see only speech."""
    n = len(samples) // frame
    if n == 0:
        return samples[:0]
    frames = samples[: n * frame].reshape(n, frame)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    keep = rms > max(rel * rms.max(), floor)
    return frames[keep].reshape(-1)


class OwnerFilter(FrameProcessor):
    """Before the wake filter: drops transcripts that aren't the owner's voice.

    Audio is kept from a little before VAD start (pre-roll, because VAD only
    fires after some speech) to VAD stop. Speech-to-text may send the
    transcript before or after VAD stop, so the verdict is made when the
    transcript arrives, from the audio of the current utterance, and reused
    for any later transcript of the same utterance.

    Speech shorter than min_secs can't be matched reliably (measured: under
    about 1 s the owner and others overlap). Speech-to-text also splits one
    sentence at its pauses, so a stranger's sentence can arrive as several
    short pieces. So:
    - once the owner's voice has matched in this conversation
      (in_conversation() true since then), a short piece counts as theirs;
    - before that, a short piece is scored together with the speech just
      before it (the last 2 x min_secs). Only when there isn't enough of that
      yet does it pass, and while asleep the wake filter still needs Dost's
      name.

    on_other(text): gets a non-owner's transcript instead of dropping it
    (class mode saves the teacher). Return True if it was used.
    """

    def __init__(self, voice: OwnerVoice, min_secs: float, preroll_secs: float,
                 in_conversation=lambda: False, on_other=None, on_owner=None, **kwargs):
        super().__init__(**kwargs)
        self.voice, self.min_secs = voice, min_secs
        self.in_conversation, self.on_other, self.on_owner = in_conversation, on_other, on_owner
        self.matched = False        # owner's voice matched in this conversation
        self.recent_speech = np.zeros(0, dtype=np.float32)  # last 2 x min_secs of speech
        self.preroll = int(preroll_secs * RATE) * 2  # bytes of 16-bit audio
        self.recent = bytearray()   # rolling pre-roll
        self.utterance = None       # bytearray from VAD start
        self.speaking = False
        self.owner = None           # verdict for the current utterance, once made
        self._told = False

    def verdict(self, samples: np.ndarray) -> tuple[bool, str]:
        if not self.in_conversation():
            self.matched = False  # a new conversation must match again
        speech = speech_only(samples)
        secs = len(speech) / RATE
        window = int(2 * self.min_secs * RATE)
        if secs < self.min_secs:
            if self.matched:
                return True, f"short {secs:.1f} s, owner already matched"
            speech = np.concatenate([self.recent_speech, speech])[-window:]
            self.recent_speech = speech
            if len(speech) / RATE < self.min_secs:
                return True, f"short {secs:.1f} s, not matched yet"
        else:
            self.recent_speech = speech[-window:]
        s = self.voice.score(speech)
        if s is None:
            return True, "too little speech to match"
        ok = s >= self.voice.threshold
        self.matched = self.matched or ok
        return ok, f"score {s:.2f}, threshold {self.voice.threshold:.2f}"

    def _audio(self, frame: InputAudioRawFrame):
        if frame.sample_rate != RATE or frame.num_channels != 1:
            return  # the pipeline is set to 16 kHz mono; anything else isn't matched
        if self.speaking:
            self.utterance.extend(frame.audio)
        else:
            self.recent.extend(frame.audio)
            del self.recent[: max(0, len(self.recent) - self.preroll)]

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if not self.voice.enrolled:
            if not self._told:
                logger.info("VOICE no voiceprint enrolled; answering every voice")
                self._told = True
            await self.push_frame(frame, direction)
            return

        if isinstance(frame, InputAudioRawFrame):
            self._audio(frame)
        elif isinstance(frame, VADUserStartedSpeakingFrame):
            # The user aggregator sends this both ways; we see the upstream copy.
            self.utterance, self.recent = bytearray(self.recent), bytearray()
            self.speaking, self.owner = True, None
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            self.speaking = False
        elif isinstance(frame, TranscriptionFrame):
            if self.owner is None and self.utterance is not None:
                samples = pcm16_to_float(bytes(self.utterance))
                self.owner, why = await asyncio.to_thread(self.verdict, samples)
                logger.info(f"VOICE {'owner' if self.owner else 'not owner'} ({why})")
            if self.owner and self.on_owner:
                self.on_owner()
            if self.owner is False:
                if not (self.on_other and self.on_other(frame.text)):
                    logger.info(f"VOICE not owner, dropped: {frame.text}")
                return
        elif isinstance(frame, InterimTranscriptionFrame) and self.owner is False:
            return
        await self.push_frame(frame, direction)
