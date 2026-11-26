"""Probe: does each part of the voice loop work in Kannada, and how fast?

1. Claude: one real streamed request (also proves billing works).
2. Sarvam voice: speak Claude's reply in Kannada, save it to private/probe.wav.
3. Sarvam live speech-to-text: stream that WAV back in, as if Ajji said it.

Prints the timing of each step. Run: .venv/Scripts/python probe.py
"""

import asyncio
import os
import time
import wave
from pathlib import Path

from dotenv import load_dotenv

from pipecat.frames.frames import (
    EndFrame,
    Frame,
    InputAudioRawFrame,
    InterimTranscriptionFrame,
    LLMContextFrame,
    LLMTextFrame,
    TranscriptionFrame,
    TTSAudioRawFrame,
    TTSSpeakFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.services.anthropic.llm import AnthropicLLMService
from pipecat.services.sarvam.stt import SarvamSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transcriptions.language import Language

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
OUT = ROOT / "private" / "probe.wav"
RATE = 16000

SYSTEM = (
    "You are Dost, a warm family friend to an elderly woman you call Ajji. "
    "Reply ONLY in everyday spoken Bengaluru Kannada, in Kannada script, "
    "using the informal family register (nin, nodu, helu), never neevu/nodi/heli. "
    "One or two short sentences."
)
USER = "ಊಟ ಆಯ್ತು. ಈಗ ಯಾವ ಮಾತ್ರೆ ತಗೋಬೇಕು?"  # "Lunch is done. Which tablet now?"


class Collector(FrameProcessor):
    """Sits at the end of a pipeline and records what arrives, with timings."""

    def __init__(self, t0):
        super().__init__()
        self.t0 = t0
        self.first = {}
        self.text = []
        self.audio = bytearray()
        self.finals = []
        self.done = asyncio.Event()

    def mark(self, name):
        self.first.setdefault(name, time.perf_counter() - self.t0[0])

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMTextFrame):
            self.mark("first Claude word")
            self.text.append(frame.text)
        elif isinstance(frame, TTSAudioRawFrame):
            self.mark("first voice audio")
            self.audio.extend(frame.audio)
        elif isinstance(frame, InterimTranscriptionFrame):
            self.mark("first partial text")
        elif isinstance(frame, TranscriptionFrame):
            self.mark("final text")
            self.finals.append(frame.text)
            self.done.set()
        await self.push_frame(frame, direction)


class Tap(Collector):
    """A Collector placed mid-pipeline (between Claude and the voice)."""


async def run(processors, feed, t0, wait):
    col = Collector(t0)
    task = PipelineTask(
        Pipeline([*processors, col]),
        params=PipelineParams(audio_in_sample_rate=RATE, audio_out_sample_rate=RATE),
    )
    runner = PipelineRunner(handle_sigint=False)

    async def drive():
        await asyncio.sleep(1.5)  # let websockets connect
        t0[0] = time.perf_counter()
        await feed(task)
        await wait(col)
        await task.queue_frame(EndFrame())

    await asyncio.gather(runner.run(task), drive())
    return col


async def main():
    t0 = [time.perf_counter()]

    # 1 + 2: Claude -> Sarvam voice
    llm = AnthropicLLMService(
        api_key=os.environ["ANTHROPIC_API_KEY"],
        settings=AnthropicLLMService.Settings(model="claude-haiku-5-5"),
    )
    tts = SarvamTTSService(
        api_key=os.environ["SARVAM_API_KEY"],
        sample_rate=RATE,
        settings=SarvamTTSService.Settings(language=Language.KN_IN),
    )
    ctx = LLMContext(
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": USER}]
    )

    async def feed_llm(task):
        await task.queue_frame(LLMContextFrame(ctx))

    async def wait_audio(col):
        # wait until audio stops arriving for 2 s
        last = -1
        for _ in range(60):
            await asyncio.sleep(1)
            if len(col.audio) and len(col.audio) == last:
                break
            last = len(col.audio)

    tap = Tap(t0)
    col = await run([llm, tap, tts], feed_llm, t0, wait_audio)
    col.first.update(tap.first)
    reply = "".join(tap.text).strip()
    print("\n=== Claude + voice ===")
    print("Ajji :", USER)
    print("Dost :", reply)
    for k, v in col.first.items():
        print(f"  {k}: {v * 1000:.0f} ms")
    secs = len(col.audio) / 2 / RATE
    print(f"  audio length: {secs:.1f} s")
    OUT.parent.mkdir(exist_ok=True)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(col.audio))
    print("  saved:", OUT)

    # 3: stream the WAV into Sarvam live speech-to-text, in real time
    stt = SarvamSTTService(
        api_key=os.environ["SARVAM_API_KEY"],
        sample_rate=RATE,
        settings=SarvamSTTService.Settings(language=Language.KN_IN),
    )
    pcm = bytes(col.audio) + bytes(RATE * 2 * 2)  # plus 2 s silence so it knows she stopped
    chunk = RATE * 2 // 50  # 20 ms
    speech_end = [0.0]

    async def feed_audio(task):
        for i in range(0, len(pcm), chunk):
            await task.queue_frame(
                InputAudioRawFrame(audio=pcm[i : i + chunk], sample_rate=RATE, num_channels=1)
            )
            if i >= len(col.audio) and not speech_end[0]:
                speech_end[0] = time.perf_counter() - t0[0]
            await asyncio.sleep(0.02)

    async def wait_text(col):
        try:
            await asyncio.wait_for(col.done.wait(), 10)
        except asyncio.TimeoutError:
            pass

    col2 = await run([stt], feed_audio, t0, wait_text)
    print("\n=== Live speech-to-text ===")
    print("Heard:", " | ".join(col2.finals) or "(nothing)")
    for k, v in col2.first.items():
        print(f"  {k}: {v * 1000:.0f} ms after audio started")
    if "final text" in col2.first and speech_end[0]:
        print(f"  final text came {(col2.first['final text'] - speech_end[0]) * 1000:.0f} ms after speech ended")


if __name__ == "__main__":
    asyncio.run(main())
