"""Creates the ready-made accounts (decision 37) if they don't exist yet:
Ajji (Gangamma, Kannada), a demo blind user (Hindi, calls Dost "Mitra"), a demo
student (Asha, Hindi), and
Vinay's guardian login that sees both.

Passwords come from .env (AJJI_PASSWORD, BLIND_PASSWORD, GUARDIAN_PASSWORD) so
they never enter git. Run once:  python seed_accounts.py
The server also calls seed() at startup, so a fresh Railway/Docker box gets them.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from accounts import Accounts

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parent / ".env")


def seed(accounts: Accounts) -> list[str]:
    made = []
    people = accounts.data["people"]
    if "ajji" not in people:
        accounts.create_person(kind="older", language="kn-IN", name="Gangamma", dost_name="Dost",
                               family=[{"name": "Vinay", "relation": "mommaga (grandson)",
                                        "phone": os.environ.get("AJJI_FAMILY_PHONE", "+910000000000")}],
                               person_id="ajji", call_them="ಅಜ್ಜಿ")
        made.append("person ajji")
    if "blind" not in people:
        accounts.create_person(kind="blind", language="hi-IN", name="Ravi", dost_name="Mitra",
                               family=[], person_id="blind")
        made.append("person blind")
    if "student" not in people:
        accounts.create_person(kind="student", language="hi-IN", name="Asha", dost_name="Dost",
                               family=[], person_id="student")
        made.append("person student")
    for username, env, role, who in [("ajji", "AJJI_PASSWORD", "person", ["ajji"]),
                                     ("ravi", "BLIND_PASSWORD", "person", ["blind"]),
                                     ("student", "STUDENT_PASSWORD", "person", ["student"]),
                                     ("vinay", "GUARDIAN_PASSWORD", "guardian", ["ajji", "blind"])]:
        if username not in accounts.data["logins"] and os.environ.get(env):
            accounts.add_login(username, os.environ[env], role=role, people=who)
            made.append(f"login {username}")
    return made


if __name__ == "__main__":
    print(seed(Accounts(HERE.parent / "private" / "accounts.json")) or "nothing to do")
