"""The conversation log the guardian reads (Tharun, 29 Nov): every line the
person said to Dost, every line Dost said, and every action Dost took, with
the time. One JSON-lines file per person per day under private/ (git-ignored).

Only speech that reached Claude is logged: other voices and speech while
Dost was asleep are dropped before it (decisions 17 and 35), so they never
appear here. Actions are stored as data (tool, arguments, result); the app
turns them into words from strings.json (decision 30).

A daily summary is written by Claude from the day's log and cached next to
it; it is written again only when the log has grown.
"""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from loguru import logger
from pipecat.frames.frames import FunctionCallResultFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

WHO = ("user", "dost", "action")


class ChatLog:
    def __init__(self, folder: Path, tz: ZoneInfo):
        self.folder, self.tz = Path(folder), tz

    def _file(self, day: str) -> Path:
        return self.folder / f"{day}.jsonl"

    def add(self, who: str, when: datetime | None = None, **entry):
        if who not in WHO:
            raise ValueError(f"who must be one of {WHO}")
        when = (when or datetime.now(self.tz)).astimezone(self.tz)
        self.folder.mkdir(parents=True, exist_ok=True)
        line = {"at": when.isoformat(timespec="seconds"), "who": who, **entry}
        with self._file(when.date().isoformat()).open("a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")

    def said(self, who: str, text: str | None):
        if text and text.strip():
            self.add(who, text=text.strip())

    def action(self, tool: str, args: dict | None = None, result=None):
        self.add("action", tool=tool, args=args or {}, result=result)

    def day(self, day: str) -> list[dict]:
        f = self._file(day)
        if not f.exists():
            return []
        return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]

    def days(self) -> list[str]:
        """Days with a log, newest first."""
        if not self.folder.exists():
            return []
        return sorted((f.stem for f in self.folder.glob("*.jsonl")), reverse=True)

    def today(self) -> str:
        return datetime.now(self.tz).date().isoformat()

    # --- the daily summary, cached -------------------------------------------
    def _summary_file(self, day: str) -> Path:
        return self.folder / f"{day}.summary.json"

    def cached_summary(self, day: str, language: str) -> str | None:
        f = self._summary_file(day)
        if not f.exists():
            return None
        c = json.loads(f.read_text(encoding="utf-8"))
        if c.get("entries") == len(self.day(day)) and c.get("language") == language:
            return c["text"]
        return None

    def save_summary(self, day: str, language: str, text: str):
        self.folder.mkdir(parents=True, exist_ok=True)
        self._summary_file(day).write_text(json.dumps(
            {"entries": len(self.day(day)), "language": language, "text": text}, ensure_ascii=False),
            encoding="utf-8")


def as_text(entries: list[dict], name: str) -> str:
    """The day's log as plain lines for the summary prompt."""
    lines = []
    for e in entries:
        t = e["at"][11:16]
        if e["who"] == "action":
            lines.append(f"{t} [Dost did] {e['tool']} {json.dumps(e.get('args', {}), ensure_ascii=False)}"
                         f" -> {json.dumps(e.get('result'), ensure_ascii=False)}")
        else:
            lines.append(f"{t} {name if e['who'] == 'user' else 'Dost'}: {e['text']}")
    return "\n".join(lines)


class ToolLog(BaseObserver):
    """Logs each tool Dost ran (saved a reminder, called family...). Observers
    see a frame at every hop, so each call is logged once, by its id."""

    def __init__(self, log: ChatLog, **kwargs):
        super().__init__(**kwargs)
        self.log, self.seen = log, set()

    async def on_push_frame(self, data: FramePushed):
        f = data.frame
        if isinstance(f, FunctionCallResultFrame) and f.tool_call_id not in self.seen:
            self.seen.add(f.tool_call_id)
            try:
                self.log.action(f.function_name, dict(f.arguments or {}), f.result)
            except OSError as e:  # a full disk must never stop the conversation
                logger.warning(f"CHATLOG not saved: {e}")
