"""Accounts (decision 37): the person Dost talks to, the logins that reach them,
and the guardian who looks after several people.

- A *person* is someone Dost talks to: kind (older | blind | student), language,
  name, what they call Dost (any name, decision 5), and family to call.
- A *login* signs in: a person signs in to their own Dost; a guardian signs in
  to see everyone they look after.
- Passwords are stored only as scrypt hashes. Sign-in gives a random token.

Everything lives in one JSON file under private/ (git-ignored).
"""

import hashlib
import hmac
import json
import re
import secrets
import time
from pathlib import Path

KINDS = ("older", "blind", "student")
ROLES = ("person", "guardian")
PHONE = re.compile(r"^\+?[0-9 ]{6,16}$")


class AccountError(Exception):
    """Shown to the caller as-is; never contains a password or token."""


def _hash(password: str, salt: bytes) -> str:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


class Accounts:
    def __init__(self, path: Path):
        self.path = Path(path)
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.data = {"people": {}, "logins": {}, "tokens": {}}

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    # --- people -------------------------------------------------------------
    def create_person(self, *, kind, language, name, dost_name, family, person_id=None, call_them=None) -> dict:
        if kind not in KINDS:
            raise AccountError(f"kind must be one of {KINDS}")
        if not name.strip() or not dost_name.strip() or not language.strip():
            raise AccountError("name, language and Dost's name are all needed")
        for f in family:
            if not f.get("name", "").strip() or not f.get("relation", "").strip():
                raise AccountError("each family member needs a name and a relation")
            if not PHONE.match(f.get("phone", "")):
                raise AccountError(f"not a phone number: {f.get('phone')!r}")
        pid = person_id or "p-" + secrets.token_hex(4)
        if pid in self.data["people"]:
            raise AccountError(f"{pid} already exists")
        person = {"id": pid, "kind": kind, "language": language, "name": name.strip(),
                  "dost_name": dost_name.strip(), "wake_words": self._wake_words(dost_name),
                  "call_them": (call_them or name).strip(), "family": family, "created": int(time.time())}
        self.data["people"][pid] = person
        self._save()
        return person

    @staticmethod
    def _wake_words(dost_name: str) -> list[str]:
        # The typed name; speech-to-text may also write it in the user's script,
        # which the server's profile adds for the default name "Dost".
        return [dost_name.strip().lower()]

    def person(self, pid: str) -> dict:
        if pid not in self.data["people"]:
            raise AccountError(f"no person {pid}")
        return self.data["people"][pid]

    def update_person(self, pid: str, changes: dict) -> dict:
        p = self.person(pid)
        allowed = {"language", "name", "dost_name", "family", "call_them"}
        bad = set(changes) - allowed
        if bad:
            raise AccountError(f"can't change {sorted(bad)}")
        merged = {**p, **changes}
        # re-validate by building it again
        self.data["people"].pop(pid)
        try:
            new = self.create_person(kind=merged["kind"], language=merged["language"], name=merged["name"],
                                     dost_name=merged["dost_name"], family=merged["family"], person_id=pid,
                                     call_them=merged.get("call_them"))
        except AccountError:
            self.data["people"][pid] = p
            raise
        new["created"] = p["created"]
        self._save()
        return new

    def touch(self, pid: str, when: str):
        """When the person last talked to Dost ("HH:MM"), for the guardian."""
        if pid in self.data["people"]:
            self.data["people"][pid]["last_talked"] = when
            self._save()

    def delete_person(self, pid: str):
        """Delete my data: the person, and their place in every login."""
        self.person(pid)
        del self.data["people"][pid]
        for login in self.data["logins"].values():
            if pid in login["people"]:
                login["people"].remove(pid)
        self._save()

    # --- logins -------------------------------------------------------------
    def add_login(self, username: str, password: str, *, role: str, people: list[str],
                  name: str | None = None, phone: str | None = None):
        """A guardian's own name and phone (set at guardian setup) are what
        joins them to a person's family list when they link."""
        if role not in ROLES:
            raise AccountError(f"role must be one of {ROLES}")
        if len(password) < 8:
            raise AccountError("password needs at least 8 characters")
        if not username.strip():
            raise AccountError("pick a username")
        if username.strip().lower() in self.data["logins"]:
            raise AccountError("that username is taken; pick another")
        if phone is not None and not PHONE.match(phone):
            raise AccountError(f"not a phone number: {phone!r}")
        for pid in people:
            self.person(pid)
        salt = secrets.token_bytes(16)
        login = {"role": role, "people": list(people), "salt": salt.hex(), "hash": _hash(password, salt)}
        if name and name.strip():
            login["name"] = name.strip()
        if phone:
            login["phone"] = phone
        self.data["logins"][username.strip().lower()] = login
        self._save()

    def _check(self, username: str, password: str) -> dict:
        login = self.data["logins"].get(username.strip().lower())
        if not login or not hmac.compare_digest(login["hash"], _hash(password, bytes.fromhex(login["salt"]))):
            raise AccountError("wrong username or password")
        return login

    def sign_in(self, username: str, password: str) -> str:
        self._check(username, password)
        token = secrets.token_urlsafe(32)
        self.data["tokens"][token] = username.strip().lower()
        self._save()
        return token

    def link(self, guardian: str, person_username: str, person_password: str, relation: str) -> list[str]:
        """A guardian looks after a person once they give that person's own
        login. The guardian joins the person's family list (name, relation,
        phone), so Dost knows them in conversation and can call them."""
        if not relation.strip():
            raise AccountError("say how you're related")
        g = self.data["logins"].get(guardian)
        if not g or g["role"] != "guardian":
            raise AccountError("only a guardian can link")
        target = self._check(person_username, person_password)
        if target["role"] != "person":
            raise AccountError("that is a guardian's login, not the person's")
        for pid in target["people"]:
            if pid not in g["people"]:
                g["people"].append(pid)
            p = self.person(pid)
            if g.get("phone") and not any(f["phone"] == g["phone"] for f in p["family"]):
                p["family"].append({"name": g.get("name", guardian), "relation": relation.strip(),
                                    "phone": g["phone"]})
                self.data["people"][pid] = {**p}  # a new dict, so the live Dost reloads it
        self._save()
        return list(target["people"])

    def delete_login(self, username: str):
        self.data["logins"].pop(username.strip().lower(), None)
        self.data["tokens"] = {t: u for t, u in self.data["tokens"].items() if u != username.strip().lower()}
        self._save()

    def who(self, token: str) -> dict:
        username = self.data["tokens"].get(token or "")
        if not username or username not in self.data["logins"]:
            raise AccountError("please sign in again")
        login = self.data["logins"][username]
        return {"username": username, "role": login["role"], "people": list(login["people"]),
                "name": login.get("name"), "phone": login.get("phone")}

    def sign_out(self, token: str):
        self.data["tokens"].pop(token, None)
        self._save()

    def check_access(self, me: dict, pid: str):
        if pid not in me["people"]:
            raise AccountError("you don't look after this person")

    def people_of(self, me: dict) -> list[dict]:
        return [self.person(pid) for pid in me["people"] if pid in self.data["people"]]
