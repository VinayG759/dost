"""The yaad rakhna store (decision 34): saving, when a reminder is due, done,
later, cancel, and surviving a server restart."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from reminders import ReminderError, Reminders, resolve_when

IST = ZoneInfo("Asia/Kolkata")
NOW = datetime(2026, 11, 27, 21, 0, tzinfo=IST)  # Friday 9 pm


def at(day, hour, minute=0):
    return datetime(2026, 11, day, hour, minute, tzinfo=IST)


@pytest.fixture
def store(tmp_path):
    return Reminders(tmp_path / "r.json", IST)


# --- turning what Claude heard into a time -------------------------------

def test_tomorrow_morning():
    assert resolve_when(NOW, day="tomorrow", time="08:30") == at(28, 8, 30)


def test_today_at_a_time_already_past_is_refused():
    with pytest.raises(ReminderError, match="already passed"):
        resolve_when(NOW, day="today", time="08:00")


def test_in_minutes():
    assert resolve_when(NOW, in_minutes=10) == at(27, 21, 10)


def test_weekday_means_the_next_one():
    assert resolve_when(NOW, day="monday", time="10:00") == at(30, 10)


def test_exact_date():
    assert resolve_when(NOW, day="2026-11-29", time="18:00") == at(29, 18)


@pytest.mark.parametrize("kwargs", [
    {"day": "someday", "time": "08:00"},
    {"day": "tomorrow", "time": "8 o'clock"},
    {"day": "tomorrow"},
    {},
])
def test_unclear_times_are_refused_not_guessed(kwargs):
    with pytest.raises(ReminderError):
        resolve_when(NOW, **kwargs)


# --- the store -----------------------------------------------------------

def test_saved_reminder_is_due_only_at_its_time(store):
    store.add("sugar maatre", at(28, 8, 30), "once")
    assert store.due(at(28, 8, 29)) == []
    [r] = store.due(at(28, 8, 30))
    assert r["what"] == "sugar maatre"


def test_announced_once_reminder_is_not_repeated(store):
    store.add("sugar maatre", at(28, 8, 30), "once")
    [r] = store.due(at(28, 8, 30))
    store.mark_announced(r["id"], at(28, 8, 30))
    assert store.due(at(28, 9, 0)) == []


def test_daily_reminder_comes_back_next_day(store):
    store.add("BP maatre", at(28, 8), "daily")
    [r] = store.due(at(28, 8))
    store.mark_announced(r["id"], at(28, 8))
    assert store.due(at(28, 20)) == []
    assert len(store.due(at(29, 8))) == 1


def test_later_brings_it_back_after_the_minutes(store):
    r = store.add("sugar maatre", at(28, 8), "once")
    store.mark_announced(r["id"], at(28, 8))
    store.later(r["id"], 10, at(28, 8, 1))
    assert store.due(at(28, 8, 10)) == []
    assert len(store.due(at(28, 8, 11))) == 1


def test_done_is_kept_in_history_for_the_family(store):
    r = store.add("sugar maatre", at(28, 8), "once")
    store.done(r["id"], at(28, 8, 2))
    assert store.history()[-1]["what"] == "sugar maatre"
    assert store.history()[-1]["done_at"] == at(28, 8, 2).isoformat()


def test_cancel_removes_it(store):
    r = store.add("doctor phone", at(28, 11), "once")
    store.cancel(r["id"])
    assert store.upcoming() == []
    assert store.due(at(28, 12)) == []


def test_unknown_id_is_an_error_not_a_crash(store):
    with pytest.raises(ReminderError):
        store.done(99, NOW)


def test_bad_repeat_is_refused(store):
    with pytest.raises(ReminderError):
        store.add("x", at(28, 8), "weekly")


def test_reminders_survive_a_restart(tmp_path):
    Reminders(tmp_path / "r.json", IST).add("sugar maatre", at(28, 8), "daily")
    [r] = Reminders(tmp_path / "r.json", IST).upcoming()
    assert r["what"] == "sugar maatre" and r["repeat"] == "daily"
