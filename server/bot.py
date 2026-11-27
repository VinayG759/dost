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

import asyncio
import os
from pathlib import Path
from zoneinfo import ZoneInfo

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

import config
import yaad
from register import Register
from reminders import Reminders
from wake import WakeFilter, WakeGate

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

CONFIG = config.load()  # stops here with a clear message if any file is broken


async def run_bot(transport):
    st, user = CONFIG.settings, CONFIG.profile["user"]
    language = Language(user["language"])
    stt = SarvamSTTService(
        api_key=os.environ["SARVAM_API_KEY"],
        settings=SarvamSTTService.Settings(model=st["stt"]["model"], language=language),
    )
    llm = AnthropicLLMService(
        api_key=os.environ["ANTHROPIC_API_KEY"],
        settings=AnthropicLLMService.Settings(
            model=st["llm"]["model"],
            thinking=AnthropicLLMService.ThinkingConfig(type=st["llm"]["thinking"]),
            system_instruction=CONFIG.system_prompt,
        ),
    )
    tts = SarvamTTSService(
        api_key=os.environ["SARVAM_API_KEY"],
        settings=SarvamTTSService.Settings(
            model=st["tts"]["model"],
            voice=st["tts"]["voice"],
            pace=st["tts"]["pace"],
            language=language,
        ),
    )
    # Fixes register slips before the voice AND before Claude's memory.
    register = LLMTextProcessor(text_transforms=[("*", Register(CONFIG.autofix).transform)])

    tz = ZoneInfo(user["timezone"])
    store = Reminders(Path(__file__).resolve().parent / st["reminders"]["store"], tz)
    context = LLMContext(tools=yaad.make_tools(store, tz))
    gate = WakeGate(CONFIG.profile["dost"]["wake_words"], st["wake"]["sleep_after_secs"])
    aggregators = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            # A quick "haa" / "hmm" while Dost talks stays under speech_start_secs
            # and doesn't interrupt. "Is she finished?" is Smart Turn v3 (default).
            vad_analyzer=SileroVADAnalyzer(
                params=VADParams(start_secs=st["turns"]["speech_start_secs"])
            ),
        ),
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            WakeFilter(gate),  # asleep until she says Dost's name (decision 35)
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

    clock = None

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        nonlocal clock
        logger.info(f"{user['call_her']} connected")
        # Dost speaks first when a reminder is due (decision 6).
        clock = asyncio.create_task(
            yaad.clock(store, tz, st["reminders"]["check_every_secs"], task.queue_frames, gate.wake))

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        if clock:
            clock.cancel()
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
