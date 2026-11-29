"""Dost keeps the last conversation's language and switches only after a yes."""

import asyncio
from types import SimpleNamespace

import config
import language
from accounts import Accounts

LANGS = {"en-IN": "English", "hi-IN": "Hindi"}


def run(tool, **kw):
    out = []

    async def result(r):
        out.append(r)

    asyncio.run(tool(SimpleNamespace(result_callback=result), **kw))
    return out[0]


def test_switching_saves_the_language_for_next_time(tmp_path):
    acc = Accounts(tmp_path / "a.json")
    acc.create_person(kind="blind", language="hi-IN", name="Ram", dost_name="Dost", family=[], person_id="ram")
    fixed, told = [], []

    async def fix(code):
        fixed.append(code)

    async def notify(d):
        told.append(d)

    [switch] = language.make_tools(acc, "ram", LANGS, fix, notify)
    assert run(switch, code="en-IN")["language"] == "English"
    assert fixed == ["en-IN"] and told == [{"type": "language", "value": "en-IN"}]
    assert Accounts(tmp_path / "a.json").person("ram")["language"] == "en-IN"  # saved
    assert "error" in run(switch, code="xx-IN") and fixed == ["en-IN"]


def test_blind_and_students_can_switch_but_older_people_keep_their_language():
    assert config.load(profile_name="blind").profile["features"]["switch_language"]
    assert config.load(profile_name="student").profile["features"]["switch_language"]
    assert not config.load(profile_name="ajji").profile.get("features", {}).get("switch_language")


def test_the_prompt_asks_before_switching():
    for name in ("blind", "student"):
        prompt = config.load(profile_name=name).system_prompt
        assert "switch_language only after their yes" in prompt
        assert "that is their yes: call switch_language straight away" in prompt  # a clear ask switches at once


def test_a_pause_mid_answer_is_not_the_end_of_the_turn():
    assert config.load().settings["turns"]["pause_secs"] >= 1.0
