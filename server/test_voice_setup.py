"""Setup by voice (decision 40): language, who uses Dost, then (blind users)
the account, with the voice learnt from the setup conversation itself."""

import asyncio
from types import SimpleNamespace

import numpy as np
import pytest

import voice_setup
from accounts import Accounts

LANGS = {"hi-IN": "Hindi", "kn-IN": "Kannada"}
FAMILY = [{"name": "Asha", "relation": "sister", "phone": "+91 98450 00000"}]


@pytest.fixture
def setup(tmp_path):
    acc = Accounts(tmp_path / "accounts.json")
    acc.create_person(kind="older", language="kn-IN", name="G", dost_name="Dost", family=[],
                      person_id="ajji")
    acc.add_login("vinay", "guardianpw", role="guardian", people=["ajji"])
    state = voice_setup.SetupState()
    told, fixed, enrolled = [], [], []

    async def notify(d):
        told.append(d)

    async def fix(code):
        fixed.append(code)

    def enrol(pid):
        enrolled.append(pid)
        return state.speech_secs() >= 8

    tools = {t.__name__: t for t in voice_setup.make_tools(state, acc, LANGS, fix, enrol, notify)}

    def run(tool, **kw):
        out = []

        async def result(r):
            out.append(r)

        asyncio.run(tools[tool](SimpleNamespace(result_callback=result), **kw))
        return out[0]

    return SimpleNamespace(acc=acc, state=state, told=told, fixed=fixed, enrolled=enrolled, run=run)


def test_language_is_fixed_and_the_app_is_told(setup):
    assert "error" in setup.run("set_language", code="xx-IN")
    assert setup.run("set_language", code="hi-IN") == {"language": "Hindi"}
    assert setup.fixed == ["hi-IN"]
    assert setup.told == [{"type": "setup", "step": "language", "value": "hi-IN"}]


def test_older_or_student_is_asked_voice_or_screen(setup):
    assert "choose_mode" in setup.run("set_kind", kind="older")["next"]
    assert setup.told[-1] == {"type": "setup", "step": "kind", "value": "older"}
    assert "error" in setup.run("set_kind", kind="robot")
    setup.run("choose_mode", mode="screen")
    assert setup.told[-1] == {"type": "setup", "step": "mode", "value": "screen"}


def test_blind_carries_on_by_voice_and_cannot_pick_screen(setup):
    assert "voice" in setup.run("set_kind", kind="blind")["next"]
    assert setup.state.mode == "voice"
    assert "error" in setup.run("choose_mode", mode="screen")


def test_an_older_person_can_finish_setup_by_voice(setup):
    setup.run("set_language", code="kn-IN")
    setup.run("set_kind", kind="older")
    setup.run("choose_mode", mode="voice")
    r = setup.run("finish_setup", name="Shivanna", dost_name="Dost", username="shivanna",
                  password="12345678", family=[])
    assert r["done"] is True
    assert setup.acc.person(setup.state.person["id"])["kind"] == "older"
    assert setup.told[-1]["step"] == "done" and setup.told[-1]["voice_learnt"] is False


def test_screen_mode_cannot_finish_by_voice(setup):
    setup.run("set_language", code="kn-IN")
    setup.run("set_kind", kind="student")
    setup.run("choose_mode", mode="screen")
    assert "error" in setup.run("finish_setup", name="A", dost_name="Dost", username="asha2",
                                password="12345678", family=[])


def test_password_is_digits_only():
    p = voice_setup.new_password(8)
    assert len(p) == 8 and p.isdigit()


def finish(setup, **kw):
    args = dict(name="Ravi", dost_name="Mitra", username="ravi", password="48217390",
                family=FAMILY)
    return setup.run("finish_setup", **{**args, **kw})


def test_a_blind_users_account_is_made_and_signed_in(setup):
    setup.run("set_language", code="hi-IN")
    setup.run("set_kind", kind="blind")
    setup.state.speech = [np.zeros(16000 * 9, np.float32)]  # 9 s of their speech
    r = finish(setup)
    assert r == {"done": True, "voice_learnt": True}
    done = setup.told[-1]
    assert done["step"] == "done" and done["token"] and done["person"]["dost_name"] == "Mitra"
    pid = done["person"]["id"]
    assert setup.acc.who(done["token"])["people"] == [pid]
    assert setup.acc.person(pid)["family"] == FAMILY and setup.enrolled == [pid]


def test_not_enough_voice_yet_asks_for_more(setup):
    setup.run("set_language", code="hi-IN")
    setup.run("set_kind", kind="blind")
    r = finish(setup)
    assert r["done"] and not r["voice_learnt"] and "more" in r["voice"]


def test_setup_never_takes_over_an_existing_login(setup):
    setup.run("set_language", code="hi-IN")
    setup.run("set_kind", kind="blind")
    r = finish(setup, username="vinay")
    assert "taken" in r["error"]
    assert setup.acc.data["logins"]["vinay"]["role"] == "guardian"
    assert len(setup.acc.data["people"]) == 1  # no half-made person left behind


def test_a_bad_phone_or_order_is_refused(setup):
    assert "first" in finish(setup)["error"]  # no language or kind yet
    setup.run("set_language", code="hi-IN")
    setup.run("set_kind", kind="blind")
    assert "error" in finish(setup, family=[{"name": "A", "relation": "b", "phone": "call me"}])
    assert "error" in finish(setup, username="रवि")


def test_signing_in_by_voice_with_spoken_digits(setup):
    setup.acc.add_login("gangamma", "40712385", role="person", people=["ajji"])
    # speech-to-text may give Kannada digits and spaces; the username spelled with spaces
    r = setup.run("sign_in", username="ganga mma", password="೪೦೭ ೧೨ ೩೮೫")
    assert r["signed_in"] and r["name"] == "G"
    done = setup.told[-1]
    assert done["step"] == "signed_in" and done["person"]["id"] == "ajji"
    assert setup.acc.who(done["token"])["people"] == ["ajji"]


def test_wrong_password_by_voice_says_tries_left_then_stops(setup):
    setup.acc.add_login("gangamma", "40712385", role="person", people=["ajji"])
    r = setup.run("sign_in", username="gangamma", password="11111111")
    assert "wrong" in r["error"] and r["tries_left"] == 4
    for _ in range(4):
        setup.run("sign_in", username="gangamma", password="11111111")
    # even the right password is refused after five wrong tries in one conversation
    assert "too many" in setup.run("sign_in", username="gangamma", password="40712385")["error"]
    assert not any(t["step"] == "signed_in" for t in setup.told)


def test_a_guardian_login_cannot_sign_in_by_voice(setup):
    r = setup.run("sign_in", username="vinay", password="guardianpw")
    assert "family member" in r["error"] and not setup.told


def test_spoken_digits_in_any_script():
    assert voice_setup.spoken_digits("४० ७1 ೨") == "40712"


def test_setup_ends_by_saying_the_account_is_ready():
    import config
    prompt = config.load(profile_name="setup").system_prompt
    assert "their account is set up and you can talk now" in prompt
