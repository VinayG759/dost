"""Students (decision 23): Dost listens quietly in class and, later, talks the
student through what was taught that day, in the student's own language.

- "Dost, class shuru": Claude calls start_class. From then on, everything
  heard is saved to that day's notes and never reaches Claude, so Dost stays
  silent, unless the sentence contains Dost's name.
- "Dost, class khatam": Claude calls end_class.
- "Dost, aaj ki class samjhao": Claude calls read_class and teaches from it.

Notes are one text file per day under the profile's folder (git-ignored).
"""

from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from loguru import logger

from pipecat.frames.frames import Frame, InterimTranscriptionFrame, TranscriptionFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.services.llm_service import FunctionCallParams

from wake import _words


class ClassNotes:
    def __init__(self, folder: Path, tz: ZoneInfo, max_chars: int):
        self.folder, self.tz, self.max_chars = Path(folder), tz, max_chars

    def _file(self, day) -> Path:
        return self.folder / f"{day:%Y-%m-%d}.txt"

    def _append(self, line: str, now: datetime):
        self.folder.mkdir(parents=True, exist_ok=True)
        with self._file(now.date()).open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    def start(self, now: datetime):
        self._append(f"--- class started {now:%H:%M} ---", now)

    def end(self, now: datetime):
        self._append(f"--- class ended {now:%H:%M} ---", now)

    def add(self, text: str, now: datetime, who: str | None = None):
        # who: "teacher" / "student" once the owner's voice is known (decision 17).
        self._append(f"[{now:%H:%M}] {who + ': ' if who else ''}{text.strip()}", now)

    def read(self, day: str, now: datetime) -> str:
        d = day.strip().lower()
        if d == "today":
            date = now.date()
        elif d == "yesterday":
            date = now.date() - timedelta(days=1)
        else:
            try:
                date = datetime.strptime(d, "%Y-%m-%d").date()
            except ValueError:
                return f"error: day must be today, yesterday or YYYY-MM-DD, got {day!r}"
        f = self._file(date)
        if not f.exists():
            return f"Nothing was recorded on {date:%d %b}."
        text = f.read_text(encoding="utf-8")
        if len(text) > self.max_chars:  # keep the start and the end of a long class
            half = self.max_chars // 2
            text = text[:half] + "\n[... middle of the class trimmed ...]\n" + text[-half:]
        return text


class ClassGate:
    def __init__(self, wake_words: list[str]):
        self.wake_words = {w.lower() for w in wake_words}
        self.recording = False

    def decide(self, text: str) -> str:
        """'save' (class speech, Dost stays quiet) or 'pass' (on to Claude)."""
        if self.recording and not (self.wake_words & set(_words(text))):
            return "save"
        return "pass"


class ClassRecorder(FrameProcessor):
    """Sits before the wake filter. While a class is on, saves what it hears.

    With the owner's voice enrolled, voices matched as someone else never get
    here (the owner filter saves them marked "teacher"). What does get here
    without Dost's name (the student, or speech too short to match) is saved
    unmarked, so Dost stays silent in class.
    """

    def __init__(self, gate: ClassGate, notes: ClassNotes, tz: ZoneInfo, **kwargs):
        super().__init__(**kwargs)
        self.gate, self.notes, self.tz = gate, notes, tz

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if self.gate.recording and isinstance(frame, InterimTranscriptionFrame):
            return
        if isinstance(frame, TranscriptionFrame) and self.gate.decide(frame.text) == "save":
            self.notes.add(frame.text, datetime.now(self.tz))
            return
        await self.push_frame(frame, direction)


def make_tools(gate: ClassGate, notes: ClassNotes, tz: ZoneInfo) -> list:
    def now():
        return datetime.now(tz)

    async def start_class(params: FunctionCallParams):
        """Start listening quietly to a class. After this you stay silent and save what is taught, until they call you by name."""
        gate.recording = True
        notes.start(now())
        logger.info("CLASS started")
        await params.result_callback({"recording": True})

    async def end_class(params: FunctionCallParams):
        """Stop recording the class when they say it is over."""
        gate.recording = False
        notes.end(now())
        logger.info("CLASS ended")
        await params.result_callback({"recording": False})

    async def read_class(params: FunctionCallParams, day: str = "today"):
        """Get what was said in class on a day, to teach it back to them.

        Args:
            day: "today", "yesterday" or YYYY-MM-DD.
        """
        await params.result_callback({"class": notes.read(day, now())})

    return [start_class, end_class, read_class]
