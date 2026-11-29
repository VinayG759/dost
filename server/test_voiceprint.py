"""Owner voice (decision 17): Dost answers only its owner's voice.

The clips in tests/audio are Sarvam voices (tests/make_voice_clips.py):
chaitra and priya (two women) and shubh (a man), each with an enrolment
passage and six short Kannada and Hindi lines.
"""

import asyncio
import tomllib
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from pipecat.frames.frames import (
    InputAudioRawFrame,
    TranscriptionFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.tests.utils import SleepFrame, run_test

from voiceprint import Embedder, OwnerFilter, OwnerVoice, cosine, fbank, speech_only

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "tests" / "audio"
SETTINGS = tomllib.loads((HERE / "settings.toml").read_text(encoding="utf-8"))["voice"]
MODEL = HERE / SETTINGS["model"]
SPEAKERS = ["chaitra", "shubh", "priya"]

needs_model = pytest.mark.skipif(not MODEL.exists(), reason="run fetch_model.py first")


def clip(name: str) -> np.ndarray:
    return sf.read(AUDIO / f"{name}.flac", dtype="float32")[0]


@pytest.fixture(scope="module")
def embedder():
    return Embedder(MODEL)


def test_fbank_shape_is_what_the_model_expects():
    feats = fbank(np.zeros(16000, dtype=np.float32) + 0.01)
    assert feats.shape == (98, 80)  # 1 s: 25 ms frames every 10 ms


def test_speech_only_drops_silence():
    tone = np.sin(np.arange(16000) / 5).astype(np.float32) * 0.3
    padded = np.concatenate([np.zeros(16000, np.float32), tone, np.zeros(16000, np.float32)])
    assert abs(len(speech_only(padded)) - 16000) <= 480


@needs_model
def test_same_speaker_clearly_beats_other_speakers(embedder):
    enrol = {s: embedder.embed(clip(f"{s}_enrol")) for s in SPEAKERS}
    same, cross = [], []
    for s in SPEAKERS:
        for i in range(1, 7):
            v = embedder.embed(speech_only(clip(f"{s}_line{i}")))
            for o in SPEAKERS:
                (same if o == s else cross).append(cosine(v, enrol[o]))
    print(f"same {min(same):.2f}-{max(same):.2f}, cross {min(cross):.2f}-{max(cross):.2f}")
    assert min(same) >= SETTINGS["threshold"] > max(cross)
    assert min(same) - max(cross) > 0.15  # a clear gap, not a coin toss


def frames_for(samples: np.ndarray, text: str):
    pcm = (samples * 32767).astype(np.int16).tobytes()
    chunks = [pcm[i:i + 640] for i in range(0, len(pcm), 640)]  # 20 ms
    audio = [InputAudioRawFrame(audio=c, sample_rate=16000, num_channels=1) for c in chunks]
    return [VADUserStartedSpeakingFrame(), *audio, VADUserStoppedSpeakingFrame(),
            TranscriptionFrame(text=text, user_id="", timestamp=""), SleepFrame(sleep=1.0)]


def owner_filter(tmp_path, embedder, enrol_with=None, on_other=None, awake=lambda: True):
    voice = OwnerVoice(tmp_path / "voiceprint.json", embedder, SETTINGS["threshold"])
    if enrol_with:
        voice.enrol(clip(enrol_with), min_secs=SETTINGS["enrol_min_secs"])
    return OwnerFilter(voice, SETTINGS["min_secs"], SETTINGS["preroll_secs"],
                       in_conversation=awake, on_other=on_other)


def pieces(name, secs=0.6):
    """A sentence cut at its pauses into short pieces, as speech-to-text sends it."""
    speech = speech_only(clip(name))
    n = int(secs * 16000)
    return [speech[i:i + n] for i in range(0, len(speech) - n + 1, n)]


def texts(down):
    return [f.text for f in down if isinstance(f, TranscriptionFrame)]


@needs_model
def test_owner_passes_and_a_stranger_is_dropped(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder, "chaitra_enrol")
    sent = frames_for(clip("chaitra_line1"), "owner") + frames_for(clip("priya_line1"), "other")
    down, _ = asyncio.run(run_test(f, frames_to_send=sent))
    assert texts(down) == ["owner"]


@needs_model
def test_male_voice_is_dropped_for_a_female_owner(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder, "chaitra_enrol")
    down, _ = asyncio.run(run_test(f, frames_to_send=frames_for(clip("shubh_line4"), "other")))
    assert texts(down) == []


@needs_model
def test_short_speech_passes_unmatched(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder, "chaitra_enrol")
    short = speech_only(clip("priya_line3"))[: int(0.6 * 16000)]
    down, _ = asyncio.run(run_test(f, frames_to_send=frames_for(short, "haa")))
    assert texts(down) == ["haa"]


@needs_model
def test_no_voiceprint_answers_everyone(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder)
    down, _ = asyncio.run(run_test(f, frames_to_send=frames_for(clip("priya_line1"), "anyone")))
    assert texts(down) == ["anyone"]


@needs_model
def test_a_stranger_goes_to_on_other_in_class(tmp_path, embedder):
    saved = []
    f = owner_filter(tmp_path, embedder, "shubh_enrol", on_other=lambda t: saved.append(t) or True)
    sent = frames_for(clip("chaitra_line4"), "teacher") + frames_for(clip("shubh_line4"), "student")
    down, _ = asyncio.run(run_test(f, frames_to_send=sent))
    assert saved == ["teacher"] and texts(down) == ["student"]


@needs_model
def test_voiceprint_is_saved_and_loaded(tmp_path, embedder):
    path = tmp_path / "voiceprint.json"
    OwnerVoice(path, embedder, 0.35).enrol(clip("chaitra_enrol"), min_secs=8)
    assert OwnerVoice(path, embedder, 0.35).enrolled


@needs_model
def test_enrolment_too_short_is_refused(tmp_path, embedder):
    with pytest.raises(ValueError):
        OwnerVoice(tmp_path / "v.json", embedder, 0.35).enrol(clip("chaitra_line1"), min_secs=8)


@needs_model
def test_a_strangers_sentence_cut_into_short_pieces_is_still_caught(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder, "chaitra_enrol")
    sent = [fr for i, piece in enumerate(pieces("priya_line4")) for fr in frames_for(piece, f"p{i}")]
    down, _ = asyncio.run(run_test(f, frames_to_send=sent))
    assert texts(down) == ["p0"]  # only the first piece, before there was enough to score


@needs_model
def test_once_the_owner_matched_her_short_answers_pass(tmp_path, embedder):
    f = owner_filter(tmp_path, embedder, "chaitra_enrol")
    sent = frames_for(clip("chaitra_line4"), "request")
    sent += [fr for i, piece in enumerate(pieces("chaitra_line1")) for fr in frames_for(piece, f"haa{i}")]
    down, _ = asyncio.run(run_test(f, frames_to_send=sent))
    assert texts(down)[0] == "request" and len(texts(down)) == 1 + len(pieces("chaitra_line1"))


@needs_model
def test_a_new_conversation_must_match_again(tmp_path, embedder):
    state = {"awake": True}
    f = owner_filter(tmp_path, embedder, "chaitra_enrol", awake=lambda: state["awake"])
    f.matched = True
    state["awake"] = False  # Dost fell asleep: a stranger's short pieces no longer pass freely
    sent = [fr for i, piece in enumerate(pieces("priya_line4")) for fr in frames_for(piece, f"p{i}")]
    down, _ = asyncio.run(run_test(f, frames_to_send=sent))
    assert texts(down) == ["p0"]
