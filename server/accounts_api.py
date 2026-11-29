"""HTTP routes for accounts, used by the app and the guardian web page.

The server (bot.py) mounts this with:
    app.include_router(accounts_api.router(accounts, reminders_for))
where reminders_for(person_id) returns that person's Reminders store.

Every route except login and setup needs "Authorization: Bearer <token>".
A login only ever reaches the people it looks after.
"""

from datetime import datetime

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from accounts import AccountError, Accounts
from reminders import ReminderError, resolve_when


class Login(BaseModel):
    username: str
    password: str


class FamilyMember(BaseModel):
    name: str
    relation: str
    phone: str


class Setup(BaseModel):
    kind: str
    language: str
    name: str
    dost_name: str
    call_them: str | None = None
    family: list[FamilyMember] = []
    username: str
    password: str


class Changes(BaseModel):
    language: str | None = None
    name: str | None = None
    dost_name: str | None = None
    call_them: str | None = None
    family: list[FamilyMember] | None = None


class NewReminder(BaseModel):
    what: str
    day: str
    time: str
    repeat: str = "once"


def router(accounts: Accounts, reminders_for) -> APIRouter:
    r = APIRouter(prefix="/api")

    def fail(e: Exception, code=400):
        raise HTTPException(status_code=code, detail=str(e))

    def me(authorization: str | None) -> dict:
        token = (authorization or "").removeprefix("Bearer ").strip()
        try:
            return accounts.who(token)
        except AccountError as e:
            fail(e, 401)

    def reachable(authorization, pid) -> dict:
        m = me(authorization)
        try:
            accounts.check_access(m, pid)
            return accounts.person(pid)
        except AccountError as e:
            fail(e, 403)

    def summary(p: dict) -> dict:
        store = reminders_for(p["id"])
        tz = store.tz
        now = datetime.now(tz)
        today = now.date().isoformat()
        hist = store.history()
        done_today = [h for h in hist if h["done_at"][:10] == today]
        upcoming = [x for x in store.upcoming() if not x.get("announced")]
        no_answer = [x for x in store.upcoming() if x.get("status") == "no answer"]
        return {**p, "done_today": len(done_today), "no_answer": len(no_answer),
                "next": upcoming[0] if upcoming else None, "last_talked": p.get("last_talked")}

    @r.post("/login")
    def login(body: Login):
        try:
            token = accounts.sign_in(body.username, body.password)
        except AccountError as e:
            fail(e, 401)
        return {"token": token, **accounts.who(token)}

    @r.post("/logout")
    def logout(authorization: str | None = Header(None)):
        accounts.sign_out((authorization or "").removeprefix("Bearer ").strip())
        return {"ok": True}

    @r.post("/setup")
    def setup(body: Setup):
        try:
            p = accounts.create_person(kind=body.kind, language=body.language, name=body.name,
                                       dost_name=body.dost_name, call_them=body.call_them,
                                       family=[f.model_dump() for f in body.family])
            try:
                accounts.add_login(body.username, body.password, role="person", people=[p["id"]])
            except AccountError:
                accounts.delete_person(p["id"])
                raise
            token = accounts.sign_in(body.username, body.password)
        except AccountError as e:
            fail(e)
        return {"token": token, **accounts.who(token), "person": p}

    @r.get("/me")
    def get_me(authorization: str | None = Header(None)):
        m = me(authorization)
        return {**m, "people": [summary(p) for p in accounts.people_of(m)]}

    @r.patch("/people/{pid}")
    def change(pid: str, body: Changes, authorization: str | None = Header(None)):
        reachable(authorization, pid)
        changes = {k: v for k, v in body.model_dump().items() if v is not None}
        try:
            return accounts.update_person(pid, changes)
        except AccountError as e:
            fail(e)

    @r.delete("/people/{pid}")
    def delete(pid: str, authorization: str | None = Header(None)):
        reachable(authorization, pid)
        accounts.delete_person(pid)
        return {"deleted": pid}

    @r.get("/people/{pid}/reminders")
    def list_reminders(pid: str, authorization: str | None = Header(None)):
        reachable(authorization, pid)
        store = reminders_for(pid)
        return {"upcoming": store.upcoming(), "history": store.history()[-30:]}

    @r.post("/people/{pid}/reminders")
    def add_reminder(pid: str, body: NewReminder, authorization: str | None = Header(None)):
        reachable(authorization, pid)
        store = reminders_for(pid)
        try:
            when = resolve_when(datetime.now(store.tz), day=body.day, time=body.time)
            return store.add(body.what, when, body.repeat)
        except ReminderError as e:
            fail(e)

    return r
