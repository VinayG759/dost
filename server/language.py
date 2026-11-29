"""Talking in another language (Tharun, 29 Nov): Dost keeps the language of
the last conversation. If the person speaks another language or asks for one,
Dost asks which they want and switches only after their yes (switch_language).
The choice is saved to their account, so the next conversation continues in
it. Older people keep the language chosen at setup (decision 2), so their
profile doesn't offer this.
"""

from loguru import logger
from pipecat.services.llm_service import FunctionCallParams

from accounts import AccountError, Accounts


def make_tools(accounts: Accounts, person_id: str, languages: dict, fix_language, notify) -> list:
    """fix_language(code): sets speech-to-text and the voice to that language."""

    async def switch_language(params: FunctionCallParams, code: str):
        """Switch to another language once they've said yes to it. Then speak only that language.

        Args:
            code: The language code, e.g. "en-IN" for English, "hi-IN" for Hindi, "kn-IN" for Kannada.
        """
        if code not in languages:
            result = {"error": f"unknown code {code!r}", "codes": languages}
        else:
            try:
                accounts.update_person(person_id, {"language": code})
            except AccountError as e:
                result = {"error": str(e)}
            else:
                await fix_language(code)
                await notify({"type": "language", "value": code})
                result = {"language": languages[code],
                          "next": f"from now on speak only {languages[code]}, in its own script"}
        logger.info(f"LANGUAGE switch_language({code}) -> {result}")
        await params.result_callback(result)

    return [switch_language]
