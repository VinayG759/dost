"""Dost voice loop: live speech in -> Claude -> voice out, for each profile
(Ajji in Kannada; blind users and students in the language chosen at setup).

Decisions 26-28 in docs/decisions.md:
- runs on our server; the keys stay here, never in the phone app
- every stage streams and overlaps (speech-to-text while she talks, voice
  sentence by sentence while Claude is still writing)
- interruptions: Dost stops at once and remembers only what she heard;
  short sounds ("haa", "hmm") don't count as interruptions

The phone or browser talks to us over one WebSocket (works behind HTTPS
proxies such as Railway, which take only TCP): /ws?user=<profile>, frames in
Pipecat's protobuf format, mic 16 kHz in, voice 24 kHz out.

Run:   .venv/Scripts/python bot.py
Open:  http://localhost:7860/              (Ajji)
       http://localhost:7860/?user=blind   (a blind user)
       http://localhost:7860/?user=student (a student: class mode)
"""

import asyncio
import io
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import soundfile as sf
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Header, Request, WebSocket
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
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
from pipecat.processors.frameworks.rtvi.frames import RTVIServerMessageFrame
from pipecat.serializers.protobuf import ProtobufFrameSerializer
from pipecat.services.anthropic.llm import AnthropicLLMService
from pipecat.services.sarvam.stt import SarvamSTTService
from pipecat.services.sarvam.tts import SarvamTTSService
from pipecat.transcriptions.language import Language
from pipecat.transports.websocket.fastapi import FastAPIWebsocketParams, FastAPIWebsocketTransport
from sarvamai import SarvamAI

import accounts_api
import classes
import config
import family
import seed_accounts
from accounts import AccountError, Accounts
import voiceprint
import yaad
from register import Register
from reminders import Reminders
from wake import WakeFilter, WakeGate

HERE = Path(__file__).resolve().parent
# Keys live in .env next to the repo; DOST_ENV_FILE points elsewhere (e.g. a worktree).
load_dotenv(os.environ.get("DOST_ENV_FILE") or HERE.parent / ".env")
KEYS = ["SARVAM_API_KEY", "ANTHROPIC_API_KEY"]
SETTINGS = config.load().settings
VOICE = SETTINGS["voice"]
DATA = HERE  # store paths in settings.toml are relative to this (tests move it)
ACCOUNTS = Accounts(HERE.parent / "private" / "accounts.json")


def _embedder():
    model = HERE / VOICE["model"]
    if not model.exists():
        logger.warning(f"VOICE model missing ({model.name}; run fetch_model.py): answering every voice")
        return None
    return voiceprint.Embedder(model)


EMBEDDER = _embedder()
_SPELLINGS: dict[tuple[str, str], list[str]] = {}


def spellings(name: str, language: str) -> list[str]:
    """How speech-to-text may write a custom Dost name ("Mitra" -> "मित्र"),
    from Sarvam's transliteration. Cached; nothing if it fails."""
    k = (name.strip().lower(), language)
    if k not in _SPELLINGS:
        _SPELLINGS[k] = []
        if language != "en-IN" and os.environ.get("SARVAM_API_KEY"):
            try:
                r = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"]).text.transliterate(
                    input=name, source_language_code="en-IN", target_language_code=language)
                _SPELLINGS[k] = [r.transliterated_text.strip().lower()]
            except Exception as e:  # a missing spelling only means the Latin one is used
                logger.warning(f"WAKE no {language} spelling for {name!r}: {e}")
    return _SPELLINGS[k]


class Profile:
    """One user Dost talks to (an accounts person, or a base profile): its
    config, reminders, voiceprint and live state, all keyed by its id."""

    def __init__(self, key: str, base: str, person: dict | None):
        self.key, self.base = key, base
        self.refresh(person)
        settings = self.config.settings
        self.store = Reminders(DATA / settings["reminders"]["store"], self.tz)
        self.voice = voiceprint.OwnerVoice(DATA / settings["voice"]["store"], EMBEDDER,
                                           settings["voice"]["threshold"])
        self.gate = None  # set while a conversation is live, for the page
        self.live = None  # (websocket, task) of the one live conversation
        self.has_classes = bool(self.config.profile.get("features", {}).get("class_notes"))
        self.class_gate = classes.ClassGate(self.config.profile["dost"]["wake_words"])
        self.notes = (classes.ClassNotes(DATA / settings["classes"]["folder"], self.tz,
                                         settings["classes"]["max_chars"])
                      if self.has_classes else None)

    def refresh(self, person: dict | None):
        """Re-reads the files and the person (they may have changed in the app)."""
        self.person = person
        extra = spellings(person["dost_name"], person["language"]) if person else []
        self.config = config.load(profile_name=self.base, person=person, key=self.key,
                                  extra_wake_words=extra)  # stops with a clear message if broken
        self.tz = ZoneInfo(self.config.profile["user"]["timezone"])
        if hasattr(self, "class_gate"):
            self.class_gate.wake_words = {w.lower() for w in self.config.profile["dost"]["wake_words"]}


PROFILES: dict[str, Profile] = {}
DEFAULT = config.default_profile()


def profile_for(key: str | None) -> Profile:
    """A person id from accounts, or a base profile name (ajji / blind /
    student); anything else means the default."""
    people = ACCOUNTS.data["people"]
    key = key or DEFAULT
    if key not in people and key not in config.profile_names():
        key = DEFAULT
    person = people.get(key)
    base = SETTINGS["kinds"][person["kind"]] if person else key
    p = PROFILES.get(key)
    if p is None:
        p = PROFILES[key] = Profile(key, base, person)
    elif person is not p.person:  # accounts replaces the dict when a person changes
        p.refresh(person)
    return p


def reminders_for(pid: str) -> Reminders:
    return profile_for(pid).store


def missing_keys() -> list[str]:
    return [k for k in KEYS if not os.environ.get(k)]


app = FastAPI()
app.include_router(accounts_api.router(ACCOUNTS, reminders_for))


@app.get("/api/dost/state")
async def state(user: str | None = None):
    p = profile_for(user)
    def when(iso):
        return f"{datetime.fromisoformat(iso).astimezone(p.tz):%a %d %b, %H:%M}"
    return {
        "user": p.key,
        "name": p.config.profile["dost"]["name"],
        "missing_keys": missing_keys(),
        "awake": bool(p.gate and p.gate.awake),
        "voice_enrolled": p.voice.enrolled,
        "recording_class": p.class_gate.recording,
        "upcoming": [{"what": r["what"], "repeat": r["repeat"], "when": when(r["due"])}
                     for r in p.store.upcoming() if not r["announced"]],
        "history": [{"what": h["what"], "when": when(h["done_at"])}
                    for h in reversed(p.store.history()[-10:])],
    }


def to_16k_mono(data: bytes) -> np.ndarray:
    audio, rate = sf.read(io.BytesIO(data), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    if rate != voiceprint.RATE:
        n = int(len(audio) * voiceprint.RATE / rate)
        audio = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio)
    return audio.astype(np.float32)


def refused(authorization: str | None, pid: str | None) -> JSONResponse | None:
    """A voiceprint is changed only by a login that looks after that person."""
    try:
        me = ACCOUNTS.who((authorization or "").removeprefix("Bearer ").strip())
        ACCOUNTS.check_access(me, pid or "")
    except AccountError as e:
        return JSONResponse({"error": str(e)}, status_code=401)
    return None


# Voice learning (decision 17): the app sends ~15 s of the owner speaking.
@app.post("/api/voice/enrol")
async def enrol(request: Request, user: str | None = None,
                authorization: str | None = Header(None)):
    if no := refused(authorization, user):
        return no
    p = profile_for(user)
    if EMBEDDER is None:
        return JSONResponse({"error": "voice model not installed"}, status_code=503)
    try:
        samples = voiceprint.speech_only(to_16k_mono(await request.body()))
        result = await asyncio.to_thread(p.voice.enrol, samples, VOICE["enrol_min_secs"])
    except (ValueError, RuntimeError, sf.LibsndfileError) as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    return result


@app.delete("/api/voice/enrol")
async def unenrol(user: str | None = None, authorization: str | None = Header(None)):
    if no := refused(authorization, user):
        return no
    profile_for(user).voice.forget()
    return {"enrolled": False}


@app.websocket("/ws")
async def ws(websocket: WebSocket, user: str | None = None):
    await websocket.accept()
    if missing_keys():
        # Round 2 rule: start without keys and say so, never crash.
        logger.warning(f"key not set: {', '.join(missing_keys())}; not starting a conversation")
        await websocket.close(code=4001, reason="key not set")
        return
    p = profile_for(user)
    if p.live:  # one live Dost per profile: a new connection ends the old one
        old_ws, old_task = p.live
        logger.info(f"{p.key}: a new connection replaces the old one")
        try:
            await old_ws.close(code=4002, reason="replaced")
        except RuntimeError:
            pass  # already closed
        await old_task.cancel()
    transport = FastAPIWebsocketTransport(
        websocket=websocket,
        params=FastAPIWebsocketParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            add_wav_header=False,
            serializer=ProtobufFrameSerializer(),
        ),
    )
    await run_bot(transport, websocket, p)


async def run_bot(transport, websocket: WebSocket, p: Profile):
    cfg = p.config
    st, user = cfg.settings, cfg.profile["user"]
    # Decision 2: the language is chosen at setup and fixed; nothing is detected.
    language = Language(user["language"])
    stt = SarvamSTTService(
        api_key=os.environ["SARVAM_API_KEY"],
        mode=st["stt"].get("mode"),
        settings=SarvamSTTService.Settings(model=st["stt"]["model"], language=language),
    )
    llm = AnthropicLLMService(
        api_key=os.environ["ANTHROPIC_API_KEY"],
        settings=AnthropicLLMService.Settings(
            model=st["llm"]["model"],
            thinking=AnthropicLLMService.ThinkingConfig(type=st["llm"]["thinking"]),
            system_instruction=cfg.system_prompt,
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
    register = LLMTextProcessor(text_transforms=[("*", Register(cfg.autofix).transform)])

    tz, store = p.tz, p.store
    task = None

    async def notify(data: dict):
        # Tells the app (RTVI server message): reminder_due, reminder_closed, call...
        if task:
            await task.queue_frames([RTVIServerMessageFrame(data=data)])

    tools = yaad.make_tools(store, tz, notify)
    # Decision 19: only numbers from the account's family list are ever dialled.
    tools += family.make_tools(p.person["family"] if p.person else [], notify)
    if p.has_classes:
        tools += classes.make_tools(p.class_gate, p.notes, tz)
    context = LLMContext(tools=tools)
    gate = WakeGate(cfg.profile["dost"]["wake_words"], st["wake"]["sleep_after_secs"],
                    min_chars=st["wake"]["min_chars"])
    p.gate = gate
    aggregators = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            # A quick "haa" / "hmm" while Dost talks stays under speech_start_secs
            # and doesn't interrupt. "Is she finished?" is Smart Turn v3 (default).
            vad_analyzer=SileroVADAnalyzer(
                params=VADParams(start_secs=st["turns"]["speech_start_secs"])
            ),
            # Speech we drop (asleep, not the owner) leaves a turn with no
            # transcript. Pipecat's default then speaks a fixed "please repeat"
            # prompt, which made Dost talk while asleep. Never answer those.
            empty_user_turn=None,
        ),
    )

    def talked():
        if p.person:  # the guardian sees when they last talked (decision 37)
            ACCOUNTS.touch(p.key, f"{datetime.now(tz):%H:%M}")

    def in_class(text: str) -> bool:
        # Not the owner's voice while a class is on: the teacher (decision 17).
        if p.has_classes and p.class_gate.recording:
            p.notes.add(text, datetime.now(tz), who="teacher")
            return True
        return False

    owner = voiceprint.OwnerFilter(p.voice, VOICE["min_secs"], VOICE["preroll_secs"],
                                   in_conversation=lambda: gate.awake, on_other=in_class)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            owner,  # answers only its owner's voice (decision 17)
            # In class, save what's taught and stay silent (decision 23).
            *([classes.ClassRecorder(p.class_gate, p.notes, tz)] if p.has_classes else []),
            WakeFilter(gate, on_heard=talked),  # asleep until they say Dost's name (decision 35)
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
        params=PipelineParams(
            enable_metrics=True,
            audio_in_sample_rate=st["audio"]["in_rate"],
            audio_out_sample_rate=st["audio"]["out_rate"],
        ),
        observers=[latency],
    )
    p.live = (websocket, task)

    clock = None

    @transport.event_handler("on_client_connected")
    async def on_connected(transport, client):
        nonlocal clock
        logger.info(f"{p.key} connected")
        # Dost speaks first when a reminder is due (decision 6).
        clock = asyncio.create_task(
            yaad.clock(store, tz, st["reminders"]["check_every_secs"], task.queue_frames, gate.wake,
                       ask_again_after=st["reminders"]["repeat_after_minutes"], notify=notify))

    @transport.event_handler("on_client_disconnected")
    async def on_disconnected(transport, client):
        logger.info(f"{p.key} disconnected")
        await task.cancel()

    try:
        await PipelineRunner(handle_sigint=False).run(task)
    finally:
        if clock:
            clock.cancel()
        if p.live and p.live[1] is task:  # not if a newer connection took over
            p.live, p.gate = None, None
            p.class_gate.recording = False  # a dropped connection ends class mode


# The app's pages (server/web), last, so /api/* and /ws win.
app.mount("/", StaticFiles(directory=HERE / "web", html=True), name="web")


if __name__ == "__main__":
    made = seed_accounts.seed(ACCOUNTS)  # ready-made accounts on a fresh box (decision 37)
    if made:
        logger.info(f"ACCOUNTS created: {', '.join(made)}")
    server = SETTINGS["server"]
    uvicorn.run(app, host=server["host"], port=int(os.environ.get("PORT") or server["port"]))
