"""Calling family by voice (decision 19): "maganige phone maadu".

Claude asks out loud who to call and waits for yes; then call_family finds
that person in the family list from the account and tells the phone to dial
them (an RTVI "call" message). Only numbers from the list are ever dialled:
Claude never gives a number, and a name that isn't in the list is refused.
"""

from loguru import logger

from pipecat.services.llm_service import FunctionCallParams


def _norm(text: str) -> str:
    return "".join(ch for ch in text.casefold() if ch.isalnum() or ch == " ").strip()


def find(family: list[dict], who: str) -> list[dict]:
    """Members whose name or relation matches what Claude passed."""
    w = _norm(who)
    if not w:
        return []
    exact = [f for f in family if _norm(f["name"]) == w]
    if exact:
        return exact
    def words(f):
        return set(_norm(f["name"]).split()) | set(_norm(f["relation"].replace("(", " ").replace(")", " ")).split())
    return [f for f in family if w in words(f) or set(w.split()) <= words(f)]


def make_tools(family: list[dict], notify) -> list:
    async def call_family(params: FunctionCallParams, who: str):
        """Call someone from their family list. Call only after saying who and hearing their yes.

        Args:
            who: The family member's name or relation, written as in the family list (e.g. "Vinay" or "grandson").
        """
        found = find(family, who)
        if not family:
            result = {"error": "no family numbers saved yet; they can be added in the app"}
        elif not found:
            result = {"error": f"{who!r} is not in the family list",
                      "family": [f"{f['name']} ({f['relation']})" for f in family]}
        elif len(found) > 1:
            result = {"error": "more than one person matches; ask which one",
                      "matches": [f"{f['name']} ({f['relation']})" for f in found]}
        else:
            f = found[0]
            await notify({"type": "call", "name": f["name"], "phone": f["phone"]})
            result = {"calling": f["name"]}
        logger.info(f"CALL {who!r} -> {result}")
        await params.result_callback(result)

    return [call_family]
