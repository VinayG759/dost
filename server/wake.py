"""Wake on name (decisions 5 and 35): no buttons, Dost wakes when called.

Sits between speech-to-text and the conversation. While asleep, speech
without Dost's name (the TV, other people) never reaches Claude. Hearing
the name wakes it; it stays awake while the conversation goes on, and falls
asleep again after a quiet spell. A due reminder wakes it too, so she can
answer Dost without saying its name.

The name and its spellings come from the profile, the quiet time from
settings (decision 30).
"""

import re
import time
import unicodedata

from loguru import logger

from pipecat.frames.frames import (
    BotStoppedSpeakingFrame,
    Frame,
    InterimTranscriptionFrame,
    TranscriptionFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor


def _words(text: str) -> list[str]:
    # Keep letters and Indic vowel signs/viramas (category M); split on the rest.
    cleaned = "".join(ch if unicodedata.category(ch)[0] in "LM" else " " for ch in text.lower())
    return cleaned.split()


_LONG_TO_SHORT = {"II": "I", "UU": "U", "EE": "E", "OO": "O"}


def _sound(ch: str) -> str:
    """One character as speech-to-text hears it: in any Indic script, a long
    vowel sign counts as the short one ("aa" as the vowel every letter
    already has) and the virama as nothing."""
    name = unicodedata.name(ch, "")
    if name.endswith(("SIGN VIRAMA", "VOWEL SIGN AA")):
        return ""
    head, _, vowel = name.rpartition("VOWEL SIGN ")
    if head and vowel in _LONG_TO_SHORT:
        try:
            return unicodedata.lookup(f"{head}VOWEL SIGN {_LONG_TO_SHORT[vowel]}")
        except KeyError:
            return ch
    return ch


def name_key(word: str) -> str:
    """Speech-to-text writes one spoken name several ways (ಮನಸಾ, ಮನಸ,
    ಮನ್ಸಾ): they differ only in vowel length and the virama, so they share
    this key. A different vowel (ಮನಸು) keeps a different key."""
    return "".join(_sound(ch) for ch in word.lower())


def name_keys(names) -> set[str]:
    return {name_key(n) for n in names}


def says_name(text: str, keys: set[str]) -> bool:
    """keys: from name_keys()."""
    return bool(keys & name_keys(_words(text)))


class WakeGate:
    def __init__(self, wake_words: list[str], sleep_after_secs: float, min_chars: int = 1,
                 now=time.monotonic):
        self.wake_words = name_keys(wake_words)
        self.min_chars = min_chars
        self.sleep_after = sleep_after_secs
        self.now = now
        self.awake = False
        self.last = 0.0

    def wake(self):
        self.awake, self.last = True, self.now()

    def activity(self):
        if self.awake:
            self.last = self.now()

    def hear(self, text: str) -> bool:
        """True if this sentence should go to Claude."""
        if len("".join(_words(text))) < self.min_chars:
            logger.info(f"WAKE ignored (too short, likely noise): {text}")
            return False
        if self.awake and self.now() - self.last > self.sleep_after:
            self.awake = False
            logger.info("WAKE asleep (quiet)")
        if not self.awake and says_name(text, self.wake_words):
            logger.info("WAKE awake (name heard)")
            self.awake = True
        if self.awake:
            self.last = self.now()
        return self.awake


class WakeFilter(FrameProcessor):
    """on_heard(): awaited for each sentence that goes on to Claude."""

    def __init__(self, gate: WakeGate, on_heard=None, **kwargs):
        super().__init__(**kwargs)
        self.gate, self.on_heard = gate, on_heard

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, BotStoppedSpeakingFrame):
            self.gate.activity()
        if isinstance(frame, InterimTranscriptionFrame) and not self.gate.awake:
            return  # partial words while asleep; the final one decides
        if isinstance(frame, TranscriptionFrame) and not self.gate.hear(frame.text):
            if self.gate.awake is False:
                logger.info(f"WAKE ignored (asleep): {frame.text}")
            return
        if isinstance(frame, TranscriptionFrame) and self.on_heard:
            await self.on_heard()
        await self.push_frame(frame, direction)
