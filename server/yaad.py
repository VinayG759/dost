"""Connects the yaad rakhna store to Claude (tools) and to the clock that lets
Dost speak first when a reminder is due (decisions 6 and 34).

The clock never writes Dost's words: it only tells Claude which reminder is
due ("CLOCK reminder_due ..."), and Claude says it in its own words (4c).
"""

import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from loguru import logger

from pipecat.frames.frames import FunctionCallResultProperties, LLMMessagesAppendFrame
from pipecat.services.llm_service import FunctionCallParams

from reminders import ReminderError, Reminders, resolve_when


def make_tools(store: Reminders, tz: ZoneInfo, notify=None) -> list:
    """notify(dict): an async callback that tells the app (reminder_closed)."""
    def now() -> datetime:
        return datetime.now(tz)

    async def tell(data: dict):
        if notify:
            await notify(data)

    async def reply(params: FunctionCallParams, fn, said_already: bool = False):
        """said_already: Claude said everything in the reply that called the
        tool, so a success ends the turn; an error still goes back to Claude."""
        try:
            result, ok = fn(), True
        except ReminderError as e:
            result, ok = {"error": str(e)}, False
        logger.info(f"YAAD {params.function_name}{params.arguments} -> {result}")
        await params.result_callback(
            result, properties=FunctionCallResultProperties(run_llm=not (said_already and ok)))

    async def save_reminder(params: FunctionCallParams, what: str, repeat: str,
                            day: str | None = None, time: str | None = None,
                            in_minutes: int | None = None):
        """Save a reminder once, in the same reply where you say it back as a statement. Nothing more is said after it.

        Args:
            what: What to remind her about, in her own words (e.g. her name for the tablet).
            repeat: "once" or "daily".
            day: "today", "tomorrow", a weekday like "monday", or YYYY-MM-DD. Not needed with in_minutes.
            time: 24-hour clock time HH:MM, e.g. "08:30" or "21:00". Not needed with in_minutes.
            in_minutes: Use instead of day and time when she says "in N minutes".
        """
        def run():
            when = resolve_when(now(), day=day, time=time, in_minutes=in_minutes)
            r = store.add(what, when, repeat)
            return {"saved": r["id"], "when": f"{when:%A %d %b, %H:%M}", "repeat": repeat}
        await reply(params, run, said_already=True)

    async def list_reminders(params: FunctionCallParams):
        """List her upcoming reminders, soonest first."""
        def run():
            return {"reminders": [
                {"id": r["id"], "what": r["what"], "repeat": r["repeat"],
                 "when": f"{datetime.fromisoformat(r['due']):%A %d %b, %H:%M}"}
                for r in store.upcoming() if not r["announced"]
            ], "now": f"{now():%A %d %b, %H:%M}"}
        await reply(params, run)

    async def reminder_done(params: FunctionCallParams, reminder_id: int):
        """Mark a reminder done once she says she has done it (e.g. taken the tablet).

        Args:
            reminder_id: The id from the CLOCK message or list_reminders.
        """
        await reply(params, lambda: store.done(reminder_id, now()) or {"done": reminder_id})
        await tell({"type": "reminder_closed", "id": reminder_id, "result": "done"})

    async def remind_later(params: FunctionCallParams, reminder_id: int, minutes: int):
        """Remind her again after some minutes, when she says "later".

        Args:
            reminder_id: The id from the CLOCK message.
            minutes: How many minutes from now.
        """
        def run():
            r = store.later(reminder_id, minutes, now())
            return {"later": r["id"], "when": f"{datetime.fromisoformat(r['due']):%H:%M}"}
        await reply(params, run)
        await tell({"type": "reminder_closed", "id": reminder_id, "result": "later"})

    async def cancel_reminder(params: FunctionCallParams, reminder_id: int):
        """Delete a reminder she no longer wants.

        Args:
            reminder_id: The id from list_reminders.
        """
        await reply(params, lambda: store.cancel(reminder_id) or {"cancelled": reminder_id})

    return [save_reminder, list_reminders, reminder_done, remind_later, cancel_reminder]


async def clock(store: Reminders, tz: ZoneInfo, every_secs: float, queue_frames,
                wake=lambda: None, ask_again_after=(), notify=None):
    """Every few seconds, tell Claude about any reminder that has come due, and
    ask again about one she hasn't answered (decision 44). notify(dict) tells
    the app (reminder_due)."""
    while True:
        await tick(store, tz, queue_frames, wake, ask_again_after, notify)
        await asyncio.sleep(every_secs)


async def tick(store: Reminders, tz: ZoneInfo, queue_frames, wake=lambda: None,
               ask_again_after=(), notify=None, now: datetime | None = None):
    now = now or datetime.now(tz)
    due = []
    for r in store.due(now):
        store.mark_announced(r["id"], now)
        due.append((r, 1))
    for r in store.ask_again(now, list(ask_again_after)):
        due.append((r, r["asks"]))
    for r, ask in due:
        logger.info(f"YAAD due #{r['id']} (ask {ask}): {r['what']}")
        wake()  # so she can answer without saying Dost's name
        again = f" asked_before={ask - 1}" if ask > 1 else ""
        msg = (f"CLOCK reminder_due id={r['id']} what={r['what']!r} repeat={r['repeat']}"
               f"{again} now={now:%H:%M}")
        await queue_frames([LLMMessagesAppendFrame(
            messages=[{"role": "user", "content": msg}], run_llm=True)])
        if notify:
            await notify({"type": "reminder_due", "id": r["id"], "what": r["what"],
                          "time": f"{now:%H:%M}"})
