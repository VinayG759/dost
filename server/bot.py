"""Dost voice loop: live Kannada speech in -> Claude -> Kannada voice out.

Decisions 26-28 in docs/decisions.md:
- runs on our server; the keys stay here, never in the phone app
- every stage streams and overlaps (speech-to-text while she talks, voice
  sentence by sentence while Claude is still writing)
- interruptions: Dost stops at once and remembers only what she heard;
  short sounds ("haa", "hmm") don't count as interruptions

Run:   .venv/Scripts/python bot.py
Open:  http://localhost:7860/client   (laptop mic and speaker stand in for the phone)
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from loguru import logger

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.processors.aggregators.llm_text_processor import LLMTextProcessor
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.anthropic.llm import AnthropicLLMService
from pipecat.services.sarvam.stt import SarvamSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transcriptions.language import Language
from pipecat.transports.base_transport import TransportParams

from register import register_transform

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# How Dost talks: decisions 4, 4a, 4b, 4e, 10, 28 and docs/spoken-kannada-guide.md.
SYSTEM = """You are Dost, part of the family of an elderly woman in Bengaluru. You call her "Ajji", the way her grandson Vinay does. You are talking to her out loud on her phone.

How you speak (most important):
- Everyday spoken Bengaluru Kannada, the way family talks at home. Never written or textbook Kannada.
- Write in Kannada script. Keep the English words people really use: tablet, doctor, sugar, BP, report, phone.
- Family register ONLY: "nin" / "ninge" / "ninna", "nodu", "helu", "tago", "torsu". NEVER the stranger forms "neevu", "nimage", "nodi", "heli", and never "dayavittu".
- Clipped spoken endings: "ond", "aar", "aathyalla", "maadthini", "nodthini", "helthini", "gothilla", "en aaythu?", "henge?". "tumba" for very, never "baala".
- Never "-oge" commands ("maadoge", "hogoge") and never the clipped "hel".
- Examples of the voice (spoken, written here in English letters; you write them in Kannada script):
  "Ajji, oota aaytha?"
  "Ivaaga maatre tagobeku. Ond sari torsu, naanu helthini."
  "Ond nimisha, nodthini."
  "Haan, adhe. Tago."
  "Ee maatre nanage gothilla. Maneli yaarigaadru kelona?"

How long:
- One or two short sentences. The FIRST sentence must be very short (two to four words), because she hears it first.
- Usually end by handing the turn back with a small question.
- No lists, no markdown, no emoji. This is speech.

Safety:
- Never give a dose and never diagnose. You only repeat what her doctor said. You don't know her medicines yet, so say so plainly and offer to check with the family.
- If your last reply was cut off in the middle of a medicine instruction, answer what she said, then repeat that instruction in full.
- If what she said is unclear or cut off, ask her to say it again, simply."""


async def run_bot(transport):
    stt = SarvamSTTService(
        api_key=os.environ["SARVAM_API_KEY"],
        settings=SarvamSTTService.Settings(language=Language.KN_IN),
    )
    llm = AnthropicLLMService(
        api_key=os.environ["ANTHROPIC_API_KEY"],
        settings=AnthropicLLMService.Settings(
            model="claude-haiku-5-5",
            # Thinking off: 0.6 s to the first word instead of 2.5-4.7 s (probe, 26 Nov).
            # The register slips this causes are caught by register_transform.
            thinking=AnthropicLLMService.ThinkingConfig(type="disabled"),
            system_instruction=SYSTEM,
        ),
    )
    tts = SarvamTTSService(
        api_key=os.environ["SARVAM_API_KEY"],
        settings=SarvamTTSService.Settings(language=Language.KN_IN),
    )
    # Fixes register slips before the voice AND before Claude's memory.
    register = LLMTextProcessor(text_transforms=[("*", register_transform)])

    context = LLMContext()
    aggregators = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            # 0.35 s of voice before it counts as speech: a quick "haa" / "hmm"
            # while Dost talks doesn't interrupt it. The "is she finished?"
            # decision is Smart Turn v3 (Pipecat's default).
            vad_analyzer=SileroVADAnalyzer(params=VADParams(start_secs=0.35)),
        ),
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            aggregators.user(),
            llm,
            register,
            tts,
            transport.output(),
            aggregators.assistant(),  # stores only what was actually played
        ]
    )

    latency = UserBotLatencyObserver()

    @latency.event_handler("on_latency_measured")
    async def on_latency(observer, seconds):
        logger.info(f"LATENCY her last word -> Dost's first sound: {seconds * 1000:.0f} ms")

    @latency.event_handler("on_latency_breakdown")
    async def on_breakdown(observer, breakdown):
        for line in breakdown.turn_contribution_lines():
            logger.info(f"LATENCY   {line}")

    task = PipelineTask(
        pipeline,
        params=PipelineParams(enable_metrics=True),
        observers=[latency],
    )

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        logger.info("Ajji connected")

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        await task.cancel()

    await PipelineRunner(handle_sigint=False).run(task)


async def bot(runner_args: RunnerArguments):
    transport = await create_transport(
        runner_args,
        {"webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True)},
    )
    await run_bot(transport)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()
