"""The account routes the app and guardian page call."""

from zoneinfo import ZoneInfo

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import accounts_api
from accounts import Accounts
from reminders import Reminders

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def client(tmp_path):
    acc = Accounts(tmp_path / "a.json")
    acc.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost", family=[], person_id="ajji")
    acc.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra", family=[], person_id="blind")
    acc.add_login("vinay", "guardian-pass", role="guardian", people=["ajji", "blind"])
    acc.add_login("ajji", "ajji-pass-1", role="person", people=["ajji"])
    stores = {}
    app = FastAPI()
    app.include_router(accounts_api.router(acc, lambda pid: stores.setdefault(pid, Reminders(tmp_path / f"{pid}.json", IST))))
    return TestClient(app)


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
