"""Yaad rakhna: "remember this, remind me later" (decision 34).

A small store in one JSON file on the server. Claude never works out dates
itself: it passes what she said ("tomorrow", "08:30", "in 10 minutes") and
resolve_when() turns that into a time, refusing anything unclear instead of
guessing, so Dost asks her again rather than reminding at the wrong time.
"""

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
REPEATS = ("once", "daily")


class ReminderError(Exception):
    """Something Claude passed can't be used; the message is shown to Claude."""


def resolve_when(now: datetime, day: str | None = None, time: str | None = None,
                 in_minutes: int | None = None) -> datetime:
    if in_minutes is not None:
        if in_minutes <= 0:
            raise ReminderError("in_minutes must be more than 0")
        return now + timedelta(minutes=in_minutes)
    if not day or not time:
        raise ReminderError("need both day and time (or in_minutes); ask her when")
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", time.strip())
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        raise ReminderError(f"time must be 24-hour HH:MM, got {time!r}; ask her what time")
    hour, minute = int(m[1]), int(m[2])

    d = day.strip().lower()
    if d == "today":
        date = now.date()
    elif d == "tomorrow":
        date = now.date() + timedelta(days=1)
    elif d in WEEKDAYS:
        ahead = (WEEKDAYS.index(d) - now.weekday()) % 7 or 7
        date = now.date() + timedelta(days=ahead)
    else:
        try:
            date = datetime.strptime(d, "%Y-%m-%d").date()
        except ValueError:
            raise ReminderError(f"day must be today, tomorrow, a weekday or YYYY-MM-DD, got {day!r}")

    when = datetime(date.year, date.month, date.day, hour, minute, tzinfo=now.tzinfo)
    if when <= now:
        raise ReminderError(f"{when:%d %b %H:%M} has already passed; ask her which day")
    return when


class Reminders:
    def __init__(self, path: Path, tz: ZoneInfo):
        self.path, self.tz = Path(path), tz
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.data = {"next_id": 1, "reminders": [], "history": []}

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)  # never leaves a half-written file

    def _get(self, rid: int) -> dict:
        for r in self.data["reminders"]:
            if r["id"] == rid:
                return r
        raise ReminderError(f"no reminder with id {rid}")

    def add(self, what: str, when: datetime, repeat: str) -> dict:
        if repeat not in REPEATS:
            raise ReminderError(f"repeat must be one of {REPEATS}, got {repeat!r}")
        if not what.strip():
            raise ReminderError("what to remind her about is empty")
        r = {"id": self.data["next_id"], "what": what.strip(), "due": when.isoformat(),
             "repeat": repeat, "announced": False}
        self.data["next_id"] += 1
        self.data["reminders"].append(r)
        self._save()
        return r

    def upcoming(self) -> list[dict]:
        return sorted(self.data["reminders"], key=lambda r: r["due"])

    def due(self, now: datetime) -> list[dict]:
        return [r for r in self.upcoming()
                if not r["announced"] and datetime.fromisoformat(r["due"]) <= now]

    def mark_announced(self, rid: int, now: datetime):
        r = self._get(rid)
        # Decision 44: remember when Dost asked, so it can ask again if no answer.
        r["asked_at"], r["asks"], r["status"] = now.isoformat(), 1, "waiting"
        if r["repeat"] == "daily":
            nxt = datetime.fromisoformat(r["due"])
            while nxt <= now:
                nxt += timedelta(days=1)
            r["due"] = nxt.isoformat()
        else:
            r["announced"] = True
        self._save()

    def ask_again(self, now: datetime, after_minutes: list[int]) -> list[dict]:
        """Decision 44: reminders she hasn't answered, due to be asked again
        (after_minutes counts from the first time Dost asked). After the last
        ask the status is "no answer", and Dost stops asking."""
        out = []
        for r in self.data["reminders"]:
            if r.get("status") != "waiting":
                continue
            n = r["asks"]  # asks made so far, the first included
            if n - 1 >= len(after_minutes):
                continue
            if now >= datetime.fromisoformat(r["asked_at"]) + timedelta(minutes=after_minutes[n - 1]):
                r["asks"] = n + 1
                if r["asks"] - 1 == len(after_minutes):
                    r["status"] = "no answer"
                out.append(r)
        if out:
            self._save()
        return out

    @staticmethod
    def _answered(r: dict):
        for k in ("asked_at", "asks", "status"):
            r.pop(k, None)

    def later(self, rid: int, minutes: int, now: datetime) -> dict:
        r = self._get(rid)
        self._answered(r)
        if r["repeat"] == "daily":  # the daily one stays; add a one-off copy
            return self.add(r["what"], now + timedelta(minutes=minutes), "once")
        r["due"], r["announced"] = (now + timedelta(minutes=minutes)).isoformat(), False
        self._save()
        return r

    def done(self, rid: int, now: datetime):
        r = self._get(rid)
        self.data["history"].append({"what": r["what"], "done_at": now.isoformat()})
        self._answered(r)
        if r["repeat"] == "once":
            self.data["reminders"].remove(r)
        self._save()

    def cancel(self, rid: int):
        self.data["reminders"].remove(self._get(rid))
        self._save()

    def history(self) -> list[dict]:
        return list(self.data["history"])
