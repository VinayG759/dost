"""Accounts (decision 37): setup, sign-in, the guardian's people, delete my data."""

import pytest

from accounts import AccountError, Accounts

FAMILY = [{"name": "Vinay", "relation": "mommaga (grandson)", "phone": "+919800000000"}]


@pytest.fixture
def acc(tmp_path):
    return Accounts(tmp_path / "accounts.json")


def make_ajji(acc):
    return acc.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost",
                             family=FAMILY, person_id="ajji")


def test_create_person_and_sign_in(acc):
    make_ajji(acc)
    acc.add_login("ajji", "s3cret-pass", role="person", people=["ajji"])
    token = acc.sign_in("ajji", "s3cret-pass")
    me = acc.who(token)
    assert me["role"] == "person" and me["people"] == ["ajji"]


def test_wrong_password_is_refused(acc):
    make_ajji(acc)
    acc.add_login("ajji", "s3cret-pass", role="person", people=["ajji"])
    with pytest.raises(AccountError):
        acc.sign_in("ajji", "nope")


def test_password_is_never_stored_in_plain_text(acc, tmp_path):
    make_ajji(acc)
    acc.add_login("ajji", "s3cret-pass", role="person", people=["ajji"])
    assert "s3cret-pass" not in (tmp_path / "accounts.json").read_text(encoding="utf-8")


def test_guardian_sees_everyone_they_look_after(acc):
    make_ajji(acc)
    acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra", family=[], person_id="blind")
    acc.add_login("vinay", "guardian-pass", role="guardian", people=["ajji", "blind"])
    me = acc.who(acc.sign_in("vinay", "guardian-pass"))
    assert [p["id"] for p in acc.people_of(me)] == ["ajji", "blind"]


def test_a_login_cannot_reach_someone_it_does_not_look_after(acc):
    make_ajji(acc)
    acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra", family=[], person_id="blind")
    acc.add_login("ajji", "s3cret-pass", role="person", people=["ajji"])
    me = acc.who(acc.sign_in("ajji", "s3cret-pass"))
    with pytest.raises(AccountError):
        acc.check_access(me, "blind")


def test_custom_dost_name_becomes_a_wake_word(acc):
    p = acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra", family=[])
    assert "mitra" in [w.lower() for w in p["wake_words"]]


def test_bad_setup_is_refused(acc):
    with pytest.raises(AccountError):
        acc.create_person(kind="robot", language="hi-IN", name="X", dost_name="D", family=[])
    with pytest.raises(AccountError):
        acc.create_person(kind="older", language="kn-IN", name="", dost_name="D", family=[])
    with pytest.raises(AccountError):
        acc.create_person(kind="older", language="kn-IN", name="X", dost_name="D",
                          family=[{"name": "A", "relation": "son", "phone": "call me"}])


def test_update_settings_and_delete_my_data(acc):
    make_ajji(acc)
    acc.update_person("ajji", {"dost_name": "Gelati", "language": "kn-IN"})
    assert acc.person("ajji")["dost_name"] == "Gelati"
    acc.delete_person("ajji")
    with pytest.raises(AccountError):
        acc.person("ajji")


def test_unknown_token_is_refused(acc):
    with pytest.raises(AccountError):
        acc.who("not-a-token")


def test_accounts_survive_a_restart(tmp_path):
    a = Accounts(tmp_path / "accounts.json")
    make_ajji(a)
    a.add_login("ajji", "s3cret-pass", role="person", people=["ajji"])
    b = Accounts(tmp_path / "accounts.json")
    assert b.who(b.sign_in("ajji", "s3cret-pass"))["people"] == ["ajji"]


def test_existing_username_cannot_be_taken_over(acc):
    make_ajji(acc)
    acc.add_login("vinay", "guardian-pass", role="guardian", people=["ajji"])
    with pytest.raises(AccountError, match="taken"):
        acc.add_login("vinay", "attacker-pass", role="person", people=["ajji"])
    assert acc.who(acc.sign_in("vinay", "guardian-pass"))["role"] == "guardian"


def test_what_dost_calls_them_defaults_to_their_name(acc):
    p = acc.create_person(kind="older", language="kn-IN", name="Shivanna", dost_name="Dost", family=[])
    assert p["call_them"] == "Shivanna"
    assert make_ajji_called(acc)["call_them"] == "Ajji"


def make_ajji_called(acc):
    return acc.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost", family=[], call_them="Ajji")
