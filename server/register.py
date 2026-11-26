"""Auto-fix filter (decision 4c): swaps stranger-register slips before Dost speaks.

The word list is NOT here: it is the "Auto-fix" table in the style guide,
loaded by config.py. This file only knows how to apply it.

It runs before the voice AND before Claude's memory, so Claude never sees,
and copies, its own slip. Every swap is logged for the weekly review.
"""

import re

from loguru import logger

_KN = "ಀ-೿"  # Kannada block: letters and vowel signs


class Register:
    def __init__(self, swaps: list[tuple[str, str]]):
        self._patterns = [
            (re.compile(rf"(?<![{_KN}]){re.escape(wrong)}(?![{_KN}])"), right, wrong)
            for wrong, right in swaps
        ]

    def fix(self, text: str) -> str:
        out = text
        for pattern, right, wrong in self._patterns:
            if pattern.search(out):
                logger.warning(f"auto-fix swap: {wrong!r} -> {right!r}")
                out = pattern.sub(right, out)
        if out != text:
            out = re.sub(r"\s+([,.?!])", r"\1", re.sub(r"[ \t]{2,}", " ", out)).strip()
            out = re.sub(r"^[,\s]+", "", out)
        return out

    async def transform(self, text: str, text_type) -> str:
        """Pipecat text transform: (text, type) -> text."""
        return self.fix(text)
