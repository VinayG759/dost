"""The guardian's conversation log and its cached summary."""

import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from pipecat.frames.frames import FunctionCallResultFrame
from pipecat.observers.base_observer import FramePushed

from chatlog import ChatLog, ToolLog, as_text

IST = ZoneInfo("Asia/Kolkata")


def test_lines_are_kept_per_day_with_the_time(tmp_path):
    log = ChatLog(tmp_path, IST)
    log.add("user", datetime(2026, 11, 28, 9, 5, tzinfo=IST), text="ನಿನ್ನೆ")
    log.said("user", "ದೋಸ್ತ್")
    log.said("dost", "  ಹೇಳು ಅಜ್ಜಿ ")
    log.said("dost", "")  # an empty turn (interrupted before a word) isn't logged
    assert log.days() == [log.today(), "2026-11-28"]
    today = log.day(log.today())
    assert [(e["who"], e["text"]) for e in today] == [("user", "ದೋಸ್ತ್"), ("dost", "ಹೇಳು ಅಜ್ಜಿ")]
    assert today[0]["at"].startswith(log.today()) and today[0]["at"].endswith("+05:30")
    assert log.day("2026-11-01") == []


def test_only_known_speakers(tmp_path):
    with pytest.raises(ValueError):
        ChatLog(tmp_path, IST).add("teacher", text="x")


def test_summary_is_cached_until_the_log_grows_or_the_language_changes(tmp_path):
    log = ChatLog(tmp_path, IST)
    d = log.today()
    log.said("user", "hello")
    log.save_summary(d, "en-IN", "She said hello.")
    assert log.cached_summary(d, "en-IN") == "She said hello."
    assert log.cached_summary(d, "kn-IN") is None
    log.said("dost", "hi")
    assert log.cached_summary(d, "en-IN") is None


def test_as_text_names_the_speaker_and_actions():
    entries = [{"at": "2026-11-29T16:58:00+05:30", "who": "user", "text": "call my son"},
               {"at": "2026-11-29T16:58:05+05:30", "who": "action", "tool": "call_family",
                "args": {"who": "son"}, "result": {"calling": "Rahul"}}]
    out = as_text(entries, "Kiran")
    assert "16:58 Kiran: call my son" in out and '[Dost did] call_family {"who": "son"}' in out


def test_each_tool_call_is_logged_once(tmp_path):
    log = ChatLog(tmp_path, IST)
    obs = ToolLog(log)
    f = FunctionCallResultFrame(function_name="save_reminder", tool_call_id="t1",
                                arguments={"what": "BP"}, result={"saved": 3})
    for _ in range(3):  # the observer sees it at every hop
        asyncio.run(obs.on_push_frame(FramePushed(source=None, destination=None, frame=f, direction=None, timestamp=0)))
    [e] = log.day(log.today())
    assert e["who"] == "action" and e["tool"] == "save_reminder" and e["result"] == {"saved": 3}
