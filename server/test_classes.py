"""Students (decision 23): Dost listens quietly in class, saves what it hears,
and later talks the student through that day's class."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from classes import ClassNotes, ClassGate

IST = ZoneInfo("Asia/Kolkata")
T = datetime(2026, 11, 28, 10, 5, tzinfo=IST)


@pytest.fixture
def notes(tmp_path):
    return ClassNotes(tmp_path, IST, max_chars=200)


def test_saved_lines_come_back_for_that_day(notes):
    notes.start(T)
    notes.add("Photosynthesis needs sunlight.", T)
    notes.add("Chlorophyll is green.", T)
    text = notes.read("today", T)
    assert "Photosynthesis needs sunlight." in text and "Chlorophyll is green." in text
    assert "10:05" in text


def test_nothing_recorded_is_said_plainly(notes):
    assert "nothing" in notes.read("today", T).lower()


def test_yesterday(notes):
    notes.add("Old topic.", datetime(2026, 11, 27, 9, 0, tzinfo=IST))
    assert "Old topic." in notes.read("yesterday", T)


def test_unknown_day_is_refused(notes):
    assert "error" in notes.read("someday", T).lower()


def test_long_class_is_trimmed_keeping_the_start_and_end(notes):
    for i in range(50):
        notes.add(f"line {i:02d} " + "x" * 20, T)
    text = notes.read("today", T)
    assert len(text) < 400
    assert "line 00" in text and "line 49" in text and "trimmed" in text


def test_gate_records_quietly_and_lets_the_name_through():
    g = ClassGate(["dost", "दोस्त"])
    assert g.decide("hello class") == "pass"  # not recording: normal Dost
    g.recording = True
    assert g.decide("today we study plants") == "save"
    assert g.decide("Dost, class khatam") == "pass"
    assert g.decide("दोस्त बस") == "pass"
