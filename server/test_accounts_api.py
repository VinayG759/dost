"""The account routes the app and guardian page call."""

from zoneinfo import ZoneInfo

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import accounts_api
from accounts import Accounts
from chatlog import ChatLog
from reminders import Reminders

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def client(tmp_path):
    acc = Accounts(tmp_path / "a.json")
    acc.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost", family=[], person_id="ajji")
    acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra", family=[], person_id="blind")
    acc.add_login("vinay", "guardian-pass", role="guardian", people=["ajji", "blind"])
    acc.add_login("ajji", "ajji-pass-1", role="person", people=["ajji"])
    stores, logs, asked = {}, {}, []

    async def summarize(pid, day, lang):
        asked.append((pid, day, lang))
        return f"summary of {pid} in {lang}"

    app = FastAPI()
    app.include_router(accounts_api.router(
        acc, lambda pid: stores.setdefault(pid, Reminders(tmp_path / f"{pid}.json", IST)),
        lambda pid: logs.setdefault(pid, ChatLog(tmp_path / f"chats-{pid}", IST)), summarize))
    c = TestClient(app)
    c.acc, c.logs, c.asked = acc, logs, asked
    return c


def token(c, u, p):
    return {"Authorization": "Bearer " + c.post("/api/login", json={"username": u, "password": p}).json()["token"]}


def test_guardian_sees_both_people(client):
    me = client.get("/api/me", headers=token(client, "vinay", "guardian-pass")).json()
    assert [p["id"] for p in me["people"]] == ["ajji", "blind"]


def test_wrong_password_is_401(client):
    assert client.post("/api/login", json={"username": "vinay", "password": "x"}).status_code == 401


def test_no_token_is_401(client):
    assert client.get("/api/me").status_code == 401


def test_ajji_cannot_read_the_blind_users_reminders(client):
    assert client.get("/api/people/blind/reminders", headers=token(client, "ajji", "ajji-pass-1")).status_code == 403


def test_guardian_adds_a_reminder_for_ajji(client):
    h = token(client, "vinay", "guardian-pass")
    r = client.post("/api/people/ajji/reminders", headers=h, json={"what": "BP maatre", "day": "tomorrow", "time": "08:30", "repeat": "daily"})
    assert r.status_code == 200
    up = client.get("/api/people/ajji/reminders", headers=h).json()["upcoming"]
    assert up[0]["what"] == "BP maatre"


def test_setup_creates_person_and_signs_in(client):
    r = client.post("/api/setup", json={"kind": "blind", "language": "hi-IN", "name": "Asha", "dost_name": "Saathi",
                                        "family": [{"name": "Raju", "relation": "bhai", "phone": "+91 98000 00001"}],
                                        "username": "asha", "password": "asha-pass-1"})
    assert r.status_code == 200 and r.json()["person"]["dost_name"] == "Saathi"
    me = client.get("/api/me", headers={"Authorization": "Bearer " + r.json()["token"]}).json()
    assert me["people"][0]["name"] == "Asha"


def test_bad_setup_is_400(client):
    r = client.post("/api/setup", json={"kind": "older", "language": "kn-IN", "name": "", "dost_name": "D",
                                        "family": [], "username": "x", "password": "longenough"})
    assert r.status_code == 400


def test_setup_cannot_take_over_the_guardian_login(client):
    r = client.post("/api/setup", json={"kind": "older", "language": "kn-IN", "name": "X", "dost_name": "Dost",
                                        "family": [], "username": "vinay", "password": "attacker-pass"})
    assert r.status_code == 400
    assert client.post("/api/login", json={"username": "vinay", "password": "guardian-pass"}).status_code == 200


KIRAN = {"kind": "older", "language": "kn-IN", "name": "Kiran", "dost_name": "Dost",
         "family": [], "username": "kiran", "password": "kiran-pass"}
RAHUL = {"name": "Rahul", "phone": "+91 98450 12345", "relation": "son", "username": "rahul",
         "password": "rahul-pass", "person_username": "kiran", "person_password": "kiran-pass"}


def test_guardian_setup_links_and_joins_the_family(client):
    pid = client.post("/api/setup", json=KIRAN).json()["person"]["id"]
    r = client.post("/api/guardian/setup", json=RAHUL)
    assert r.status_code == 200 and r.json()["role"] == "guardian" and r.json()["people"] == [pid]
    me = client.get("/api/me", headers={"Authorization": "Bearer " + r.json()["token"]}).json()
    assert me["name"] == "Rahul" and [p["id"] for p in me["people"]] == [pid]
    # Dost now knows him (the prompt's family list) and can call him by relation.
    assert client.acc.person(pid)["family"] == [{"name": "Rahul", "relation": "son", "phone": "+91 98450 12345"}]


def test_guardian_setup_with_the_wrong_person_password_makes_nothing(client):
    client.post("/api/setup", json=KIRAN)
    r = client.post("/api/guardian/setup", json={**RAHUL, "person_password": "nope-nope"})
    assert r.status_code == 400
    assert "rahul" not in client.acc.data["logins"]
    assert client.post("/api/login", json={"username": "rahul", "password": "rahul-pass"}).status_code == 401


def test_guardian_cannot_link_through_another_guardian(client):
    r = client.post("/api/guardian/setup", json={**RAHUL, "person_username": "vinay", "person_password": "guardian-pass"})
    assert r.status_code == 400 and "rahul" not in client.acc.data["logins"]


def test_guardian_setup_needs_a_real_phone(client):
    client.post("/api/setup", json=KIRAN)
    assert client.post("/api/guardian/setup", json={**RAHUL, "phone": "call me"}).status_code == 400


def test_a_guardian_links_a_second_person(client):
    client.post("/api/setup", json=KIRAN)
    h = {"Authorization": "Bearer " + client.post("/api/guardian/setup", json=RAHUL).json()["token"]}
    r = client.post("/api/guardian/link", headers=h, json={"relation": "grandmother", "person_username": "ajji",
                                                           "person_password": "ajji-pass-1"})
    assert r.status_code == 200 and "ajji" in r.json()["people"]
    assert client.acc.person("ajji")["family"][-1]["relation"] == "grandmother"
    # linking twice doesn't add him twice
    client.post("/api/guardian/link", headers=h, json={"relation": "grandmother", "person_username": "ajji",
                                                       "person_password": "ajji-pass-1"})
    assert len(client.acc.person("ajji")["family"]) == 1


def test_guardian_reads_the_log_and_summary(client):
    h = token(client, "vinay", "guardian-pass")
    assert client.get("/api/people/ajji/summary", headers=h).json()["text"] is None  # nothing said yet
    client.get("/api/people/ajji/chats", headers=h)  # makes the log
    log = client.logs["ajji"]
    log.said("user", "ದೋಸ್ತ್, ಹೇಗಿದ್ದೀಯ?")
    log.said("dost", "ಚೆನ್ನಾಗಿದ್ದೀನಿ ಅಜ್ಜಿ")
    log.action("save_reminder", {"what": "BP"}, {"saved": 1})
    r = client.get("/api/people/ajji/chats", headers=h).json()
    assert [e["who"] for e in r["entries"]] == ["user", "dost", "action"] and r["days"] == [log.today()]
    s = client.get("/api/people/ajji/summary?lang=hi-IN", headers=h).json()
    assert s["text"] == "summary of ajji in hi-IN" and client.asked == [("ajji", log.today(), "hi-IN")]


def test_a_person_cannot_read_someone_elses_log(client):
    h = token(client, "ajji", "ajji-pass-1")
    assert client.get("/api/people/blind/chats", headers=h).status_code == 403
    assert client.get("/api/people/blind/summary", headers=h).status_code == 403
