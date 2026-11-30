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


# --- no answer: ask again after 20 and 60 minutes, then stop (decision 44) ---

def announced(store, repeat="once"):
    r = store.add("sugar maatre", at(27, 21, 0), repeat)
    store.mark_announced(r["id"], at(27, 21, 0))
    return r["id"]


def test_no_answer_is_asked_again_at_20_and_60_minutes_then_stops(store):
    rid = announced(store)
    assert store.ask_again(at(27, 21, 19), [20, 60]) == []
    assert [r["id"] for r in store.ask_again(at(27, 21, 20), [20, 60])] == [rid]
    assert store.ask_again(at(27, 21, 40), [20, 60]) == []
    again = store.ask_again(at(27, 22, 0), [20, 60])
    assert [r["id"] for r in again] == [rid] and again[0]["status"] == "no answer"
    assert store.ask_again(at(28, 9, 0), [20, 60]) == []  # stops; never alerts anyone


def test_an_answer_stops_the_asking(store):
    rid = announced(store)
    store.done(rid, at(27, 21, 5))
    assert store.ask_again(at(27, 21, 20), [20, 60]) == []
    rid = announced(store)
    store.later(rid, 10, at(27, 21, 5))
    assert store.ask_again(at(27, 21, 20), [20, 60]) == []


def test_no_answer_survives_a_restart_for_the_guardian(tmp_path):
    s = Reminders(tmp_path / "r.json", IST)
    announced(s)
    s.ask_again(at(27, 21, 20), [20, 60])
    s.ask_again(at(27, 22, 0), [20, 60])
    assert [r["status"] for r in Reminders(tmp_path / "r.json", IST).upcoming()] == ["no answer"]


def test_a_daily_reminder_is_asked_again_and_tomorrow_starts_fresh(store):
    rid = announced(store, "daily")
    assert [r["id"] for r in store.ask_again(at(27, 21, 20), [20, 60])] == [rid]
    store.mark_announced(rid, at(28, 21, 0))  # tomorrow's turn
    assert store.ask_again(at(28, 21, 10), [20, 60]) == []


def test_the_clock_tells_claude_and_the_app(store):
    import asyncio
    import yaad
    store.add("bill", at(27, 21, 0), "once")
    frames, told = [], []

    async def queue(fs):
        frames.extend(fs)

    async def notify(d):
        told.append(d)

    asyncio.run(yaad.tick(store, IST, queue, ask_again_after=[20, 60], notify=notify, now=at(27, 21, 0)))
    asyncio.run(yaad.tick(store, IST, queue, ask_again_after=[20, 60], notify=notify, now=at(27, 21, 20)))
    texts = [f.messages[0]["content"] for f in frames]
    assert "asked_before" not in texts[0] and "asked_before=1" in texts[1]
    assert told == [{"type": "reminder_due", "id": 1, "what": "bill", "time": "21:00"},
                    {"type": "reminder_due", "id": 1, "what": "bill", "time": "21:20"}]


def test_done_and_later_tell_the_app(store):
    import asyncio
    import asyncio
    from types import SimpleNamespace
    import yaad
    told = []

    async def notify(d):
        told.append(d)

    async def result(_, properties=None):
        pass

    tools = {t.__name__: t for t in yaad.make_tools(store, IST, notify)}
    a = store.add("bill", at(27, 21, 0), "once")["id"]
    b = store.add("call", at(27, 21, 0), "once")["id"]
    p = SimpleNamespace(result_callback=result, function_name="x", arguments={})
    asyncio.run(tools["reminder_done"](p, reminder_id=a))
    asyncio.run(tools["remind_later"](p, reminder_id=b, minutes=10))
    assert told == [{"type": "reminder_closed", "id": a, "result": "done"},
                    {"type": "reminder_closed", "id": b, "result": "later"}]


def test_a_saved_reminder_ends_the_turn_and_an_error_goes_back_to_claude(store):
    # Gangamma's phone test, 30 Nov: Dost said the reminder back, saved it, then
    # said it again. The reply that saves already said it, so a save ends there.
    import asyncio
    from types import SimpleNamespace
    import yaad
    got = []

    async def result(r, properties=None):
        got.append((r, properties.run_llm))

    tools = {t.__name__: t for t in yaad.make_tools(store, IST)}
    p = SimpleNamespace(result_callback=result, function_name="save_reminder", arguments={})
    asyncio.run(tools["save_reminder"](p, what="ನೀರು", repeat="once", in_minutes=2))
    asyncio.run(tools["save_reminder"](p, what="ನೀರು", repeat="sometimes", in_minutes=2))
    asyncio.run(tools["list_reminders"](p))
    assert [run for _, run in got] == [False, True, True]
    assert "saved" in got[0][0] and "error" in got[1][0]
