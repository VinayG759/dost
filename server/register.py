"""Never-say filter (decision 4c): fixes stranger-register slips before Dost speaks.

Claude, with thinking off for speed, sometimes slips into the respectful
stranger forms ("neevu", "nodi", "dayavittu"). Dost talks like family
(decision 4b), so each slip is swapped for the family form here, before the
words reach the voice AND Claude's memory, so Claude never copies its own slip.

The list mirrors "Never say" in docs/spoken-kannada-guide.md. Vinay extends it.
Every swap is logged so the weekly review can turn slips into prompt examples.
"""

import re

from loguru import logger

# (wrong form, family form). Whole words only. "" means drop the word.
SWAPS = [
    ("ದಯವಿಟ್ಟು", ""),  # dayavittu: formal "please", a stranger's word
    ("ನೀವು", "ನೀನು"),  # neevu -> nin(u)
    ("ನಿಮಗೆ", "ನಿಂಗೆ"),  # nimage -> ninge
    ("ನಿಮ್ಮ", "ನಿನ್ನ"),  # nimma -> ninna
    # "ನೋಡಿ" / "ಹೇಳಿ" are NOT swapped: they also mean "having seen / having
    # said" ("ಚೀಟಿ ನೋಡಿ ಹೇಳು"), and swapping broke those sentences (26 Nov test).
    # The prompt handles them instead.
    ("ನನಗೆ", "ನಂಗೆ"),  # nanage -> nange (written -> spoken)
    ("ಅಥವಾ", "ಇಲ್ಲಾ"),  # athava (bookish "or") -> illa
    ("ಹೇಳ್", "ಹೇಳು"),  # clipped "hel" sounds rude
    ("ತೆಗೆದುಕೊಳ್ಳಿ", "ತಗೋ"),  # tegedukolli -> tago
    ("ತಗೊಳ್ಳಿ", "ತಗೋ"),  # tagolli -> tago
    ("ಮಾಡೋಗೆ", "ಮಾಡು"),  # -oge: elder-to-younger command
    ("ಹೋಗೋಗೆ", "ಹೋಗು"),
    ("ಬಾಳ", "ತುಂಬ"),  # baala: too raw
    ("ಆಗೈತಿ", "ಆಗಿದೆ"),  # Gulbarga-side "-aithi"
]

_KN = "ಀ-೿"  # Kannada block: letters and vowel signs
_PATTERNS = [
    (re.compile(rf"(?<![{_KN}]){re.escape(bad)}(?![{_KN}])"), good, bad) for bad, good in SWAPS
]


def fix_register(text: str) -> str:
    out = text
    for pattern, good, bad in _PATTERNS:
        if pattern.search(out):
            logger.warning(f"never-say swap: {bad!r} -> {good!r}")
            out = pattern.sub(good, out)
    if out != text:
        out = re.sub(r"\s+([,.?!])", r"\1", re.sub(r"[ \t]{2,}", " ", out)).strip()
        out = re.sub(r"^[,\s]+", "", out)
    return out


async def register_transform(text: str, text_type) -> str:
    """Pipecat text transform: (text, type) -> text."""
    return fix_register(text)
