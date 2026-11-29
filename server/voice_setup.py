"""Setup by voice (decision 40): /ws?setup=1, before there is an account.

1. Dost asks which language they prefer. Speech-to-text detects the language
   meanwhile, and the voice follows it; set_language fixes both from then on.
2. In that language, Dost asks who will use it: set_kind.
3. A blind or low-vision user carries on by voice. An older person or a student
   is asked whether to carry on by voice or on the screen: choose_mode
   (decision 40). By voice, the rest is the same as for a blind user: name, Dost's name, family to call, a
   username and a password the server makes (new_password); finish_setup
   creates the account and signs in.

Someone who already has an account says so instead, and signs in by voice:
they spell their username and say their password (sign_in). The sign-in
screen can also start this conversation straight in sign-in mode.

The voiceprint (decision 17) comes from their own speech in this
conversation, so a blind user never has to read fixed sentences.

Every line is Claude's own (decision 4c); this file only holds the steps.
"""

import secrets
import unicodedata
from dataclasses import dataclass, field

import numpy as np
from loguru import logger

from pipecat.frames.frames import (
    Frame,
    InputAudioRawFrame,
    TranscriptionFrame,
    TTSUpdateSettingsFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.services.llm_service import FunctionCallParams
from pipecat.services.sarvam.tts import SarvamTTSService

from accounts import KINDS, AccountError, Accounts
from voiceprint import RATE, pcm16_to_float, speech_only


@dataclass
class SetupState:
    language: str | None = None   # fixed by set_language
    kind: str | None = None
    mode: str | None = None       # "voice" | "screen"; blind users are always "voice"
    person: dict | None = None    # once finish_setup has made the account
    voice_learnt: bool = False
    signin_tries: int = 0
    speech: list = field(default_factory=list)  # their speech so far, 16 kHz float

    def speech_secs(self) -> float:
        return sum(len(s) for s in self.speech) / RATE

    def all_speech(self) -> np.ndarray:
        return np.concatenate(self.speech) if self.speech else np.zeros(0, np.float32)


class SetupListener(FrameProcessor):
    """After speech-to-text: keeps their speech for the voiceprint, and, until
    the language is fixed, makes the voice follow the language they speak.
    on_speech() runs after each piece of speech is kept."""

    def __init__(self, state: SetupState, on_speech=None, **kwargs):
        super().__init__(**kwargs)
        self.state, self.on_speech = state, on_speech
        self.utterance = None
        self.voice_language = None

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self.utterance = bytearray()
        elif isinstance(frame, InputAudioRawFrame) and self.utterance is not None:
            if frame.sample_rate == RATE and frame.num_channels == 1:
                self.utterance.extend(frame.audio)
        elif isinstance(frame, VADUserStoppedSpeakingFrame) and self.utterance is not None:
            self.state.speech.append(speech_only(pcm16_to_float(bytes(self.utterance))))
            self.utterance = None
            if self.on_speech:
                await self.on_speech()
        elif (isinstance(frame, TranscriptionFrame) and self.state.language is None
              and frame.language and frame.language != self.voice_language):
            self.voice_language = frame.language
            logger.info(f"SETUP voice follows {frame.language} until a language is chosen")
            await self.push_frame(TTSUpdateSettingsFrame(
                delta=SarvamTTSService.Settings(language=frame.language)))
        await self.push_frame(frame, direction)


def new_password(digits: int = 8) -> str:
    """Only digits: easy to read out slowly and to type, in every language."""
    return "".join(str(secrets.randbelow(10)) for _ in range(digits))


def spoken_digits(text: str) -> str:
    """A password said aloud may come back from speech-to-text in any script's
    digits (೪, ४) or with spaces; passwords are kept in ASCII digits."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text if not c.isspace())


def make_tools(state: SetupState, accounts: Accounts, languages: dict, fix_language,
               enrol_voice, notify, password_digits: int = 8, style_for=lambda code: None,
               signin_tries: int = 5) -> list:
    """fix_language(code): sets speech-to-text and the voice to that language.
    enrol_voice(person_id) -> bool: learns their voice from the setup speech.
    style_for(code) -> str | None: how people really speak that language, from
    its family-written guide when there is one (e.g. Kannada)."""

    async def set_language(params: FunctionCallParams, code: str):
        """Fix the language they chose. From now on speak only this language.

        Args:
            code: The language code, e.g. "hi-IN" for Hindi, "kn-IN" for Kannada, "en-IN" for English.
        """
        if code not in languages:
            result = {"error": f"unknown code {code!r}", "codes": languages}
        else:
            await fix_language(code)
            state.language = code
            await notify({"type": "setup", "step": "language", "value": code})
            result = {"language": languages[code]}
            style = style_for(code)
            if style:
                result["speak_like_this"] = style
        logger.info(f"SETUP set_language({code}) -> {result}")
        await params.result_callback(result)

    async def set_kind(params: FunctionCallParams, kind: str):
        """Who will use Dost.

        Args:
            kind: "blind" (blind or low-vision), "older" (an older person) or "student".
        """
        if kind not in KINDS:
            result = {"error": f"kind must be one of {KINDS}"}
        else:
            state.kind = kind
            await notify({"type": "setup", "step": "kind", "value": kind})
            if kind == "blind":
                state.mode = "voice"
                result = {"kind": kind, "next": "everything continues by voice; ask their name"}
            else:
                result = {"kind": kind, "next": "ask, in one short question, whether they'd like to carry on "
                                                "by voice or on the screen; then call choose_mode"}
        logger.info(f"SETUP set_kind({kind}) -> {result}")
        await params.result_callback(result)

    async def choose_mode(params: FunctionCallParams, mode: str):
        """For an older person or a student: carry on setting up by voice, or on the screen.

        Args:
            mode: "voice" or "screen".
        """
        if mode not in ("voice", "screen") or state.kind not in ("older", "student"):
            result = {"error": "mode is voice or screen, and only for an older person or a student"}
        else:
            state.mode = mode
            await notify({"type": "setup", "step": "mode", "value": mode})
            result = ({"mode": mode, "next": "ask their name"} if mode == "voice" else
                      {"mode": mode, "next": "say in a few words that the rest is on the screen; nothing more"})
        logger.info(f"SETUP choose_mode({mode}) -> {result}")
        await params.result_callback(result)

    async def make_password(params: FunctionCallParams):
        """Make a new password for them. Read it out slowly, digit by digit."""
        await params.result_callback({"password": new_password(password_digits)})

    async def finish_setup(params: FunctionCallParams, name: str, dost_name: str,
                           username: str, password: str, family: list | None = None):
        """Create their account once every answer is confirmed (setup by voice only).

        Args:
            name: Their name, as they said it.
            dost_name: What they want to call you (any name).
            username: The username they agreed to, lowercase English letters and digits.
            password: The password from make_password, exactly.
            family: People to call: a list of {"name", "relation", "phone"}, each phone read back and confirmed. Empty if none.
        """
        try:
            if state.language is None or state.kind is None or state.mode != "voice":
                raise AccountError("set the language, who it's for, and voice setup first")
            user = username.strip().lower()
            if not user.isascii() or not user.replace("_", "").isalnum():
                raise AccountError("username must be English letters and digits")
            if user in accounts.data["logins"]:
                raise AccountError("that username is taken; suggest another")
            if state.person is None:
                state.person = accounts.create_person(
                    kind=state.kind, language=state.language, name=name, dost_name=dost_name,
                    family=[{k: str(f.get(k, "")) for k in ("name", "relation", "phone")}
                            for f in (family or [])])
            try:
                accounts.add_login(user, password, role="person", people=[state.person["id"]])
            except AccountError:
                accounts.delete_person(state.person["id"])
                state.person = None
                raise
            token = accounts.sign_in(user, password)
        except AccountError as e:
            result = {"error": str(e)}
            logger.info(f"SETUP finish_setup -> {result}")
            await params.result_callback(result)
            return
        state.voice_learnt = enrol_voice(state.person["id"])
        await notify({"type": "setup", "step": "done", "token": token, "person": state.person,
                      "voice_learnt": state.voice_learnt})
        result = {"done": True, "voice_learnt": state.voice_learnt}
        if not state.voice_learnt:
            result["voice"] = ("need a little more of their voice: ask them to tell you about "
                               "their day; a SETUP line will say when it is learnt")
        logger.info(f"SETUP finish_setup -> {result}")
        await params.result_callback(result)

    async def sign_in(params: FunctionCallParams, username: str, password: str):
        """Sign in someone who already has an account, once they've spelled their username and said their password.

        Args:
            username: Their username, in lowercase English letters and digits, as they spelled it.
            password: Their password exactly as they said it, digits as digits.
        """
        user = "".join(username.split()).lower()
        if state.signin_tries >= signin_tries:
            result = {"error": "too many tries; ask them to get help from family to sign in on the screen"}
        else:
            state.signin_tries += 1
            try:
                if accounts.data["logins"].get(user, {}).get("role") == "guardian":
                    raise AccountError("that is a family member's login; ask for their own")
                token = accounts.sign_in(user, spoken_digits(password))
                me = accounts.who(token)
                person = accounts.person(me["people"][0])
            except AccountError as e:
                result = {"error": str(e), "tries_left": signin_tries - state.signin_tries}
            else:
                await notify({"type": "setup", "step": "signed_in", "token": token, "person": person})
                result = {"signed_in": True, "name": person["name"], "dost_name": person["dost_name"],
                          "next": "say in a few words that they're signed in; nothing more"}
        logger.info(f"SETUP sign_in({user!r}) -> {result}")  # never the password
        await params.result_callback(result)

    return [set_language, set_kind, choose_mode, make_password, finish_setup, sign_in]
