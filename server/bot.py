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
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from fastapi.responses import FileResponse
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
from pipecat.runner.run import app, main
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
HERE = Path(__file__).resolve().parent
TZ = ZoneInfo(CONFIG.profile["user"]["timezone"])
STORE = Reminders(HERE / CONFIG.settings["reminders"]["store"], TZ)
KEYS = ["SARVAM_API_KEY", "ANTHROPIC_API_KEY"]
SESSION = {"gate": None}  # the live conversation's wake gate, for the page


def missing_keys() -> list[str]:
    return [k for k in KEYS if not os.environ.get(k)]


# The main page (decision 1, Round 2 exception) and what it shows.
@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(HERE / "web" / "index.html")


@app.get("/api/dost/state")
async def state():
    def when(iso):
        return f"{datetime.fromisoformat(iso).astimezone(TZ):%a %d %b, %H:%M}"
    gate = SESSION["gate"]
    return {
        "name": CONFIG.profile["dost"]["name"],
        "missing_keys": missing_keys(),
        "awake": bool(gate and gate.awake),
        "upcoming": [{"what": r["what"], "repeat": r["repeat"], "when": when(r["due"])}
                     for r in STORE.upcoming() if not r["announced"]],
        "history": [{"what": h["what"], "when": when(h["done_at"])}
                    for h in reversed(STORE.history()[-10:])],
    }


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

    tz, store = TZ, STORE
    context = LLMContext(tools=yaad.make_tools(store, tz))
    gate = WakeGate(CONFIG.profile["dost"]["wake_words"], st["wake"]["sleep_after_secs"])
    SESSION["gate"] = gate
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
    if missing_keys():
        # Round 2 rule: start without keys and say so, never crash.
        logger.warning(f"key not set: {', '.join(missing_keys())}; not starting a conversation")
        return
    transport = await create_transport(
        runner_args,
        {"webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True)},
    )
    await run_bot(transport)


if __name__ == "__main__":
    main()
