# Dost

**Dost is a voice friend on the phone for older people, blind or low-vision people, and students. Whoever cares for the user pays: children for their parents, parents for a blind child, or the user themselves.**

Nobody touches the screen. You call Dost by its name and talk to it in your own language, the way you talk at home.

This Round 2 prototype builds one flow end to end: **"yaad rakhna"** (remember this, remind me later). You ask Dost by voice to remember something. Dost reads it back and saves it only after your "yes". At the time, Dost speaks first and asks whether it's done.

For students it also has **class mode**: Dost listens quietly in class, then talks the student through that day's class in their own language.

## Run it

```
docker compose up
```

Then open one of these in Chrome:

| Link | Who it's for | Language |
|---|---|---|
| http://localhost:7860/ | Ajji, an older woman in Bengaluru (our real user) | Everyday spoken Kannada, in the family register |
| http://localhost:7860/?user=blind | Any blind or low-vision user | The language chosen at setup; the demo uses Hindi, mixed with English the way people talk |
| http://localhost:7860/?user=student | A student: Dost listens in class, then talks them through it | The language chosen at setup; the demo uses Hindi with English |

**Without keys** the page still opens and shows **"Key not set"**. To talk to Dost, copy `.env.example` to `.env`, add a Sarvam key and an Anthropic key, and run `docker compose up` again.

The first time, the browser asks to use the microphone. Allow it once. That is the setup step; after it, nothing needs touching. If the browser blocks sound, the page asks for one tap anywhere.

## How to use it (eyes closed)

1. **Say "Dost".** It wakes on its name. The TV and other voices are ignored while it waits. Once it has learnt its owner's voice, it answers only that voice.
2. **Say what to remember**, in your own words. For example, in Kannada: *"Dost, naale belige entoovarege sugar maatre nenpu maadu"* (remind me about my sugar tablet at 8:30 tomorrow morning). Or in Hinglish: *"Dost, kal subah nau baje bijli ka bill bharna yaad dila dena"* (remind me to pay the electricity bill at 9 tomorrow morning).
3. **Dost reads it back** and asks one question at a time (once or every day? is that right?). It saves only after you say yes.
4. **At the time, Dost speaks first.** Say "done" ("aaytu", "ho gaya") or "later, in 10 minutes".

You can also ask what's coming up, or cancel a reminder. The page shows the coming reminders and what's been done, for the family.

**Students** (`?user=student`):
1. *"Dost, class shuru"* (class is starting): Dost says one short line, then stays silent and saves what it hears, with the time.
2. *"Dost, class khatam"* (class is over): Dost stops saving.
3. *"Aaj ki class samjhao"* (explain today's class): a spoken session, one idea at a time, with small questions back to you. Cut in with your own question any time.

To try it quickly, ask for a reminder "in two minutes", say yes, and wait.

## What is real here, and what is not yet

- **Real:** live speech-to-text, Claude writing every reply on the spot (nothing is pre-written), a live voice, waking on Dost's name, knowing its owner's voice, saving reminders, and Dost speaking first when one is due.
- **The real product is an Android app.** This web page stands in for it, so the prototype starts with one command.
- **Reminders are spoken only while the page is open.** On Android they will use the phone's alarms, which ring even when an app is closed.
- **What the person says to Dost is saved for their guardian.** Every line said to Dost, Dost's replies and its actions are kept with the time, one file per day on our server, and the guardian reads a daily summary written by Claude. Only speech addressed to Dost is kept: other voices and speech while Dost is asleep are dropped before that.
- **While Dost is on, room audio goes to Sarvam's speech-to-text** so it can hear its name. On Android, a wake-word engine on the phone will listen for the name instead, and only speech after it will be sent.
- **In class mode, the whole class goes through speech-to-text**, so it costs as long as the class runs. Notes stay on our server, one file per day.
- The camera, calling family and the daily check-in are part of Dost, but not part of this prototype.

## How it works

```
phone mic ──WebSocket (/ws)──> our server ──> Sarvam speech-to-text (live, in the language chosen at setup)
                                               │
                            owner's voice? ────┤ (WeSpeaker voiceprint; other voices are dropped)
                                               │
                             wake on name ─────┤ (asleep: speech without "Dost" is dropped)
                                               v
                               Claude (Haiku, thinking off) + reminder tools
                                               │
                         word fixes for Ajji ──┤ (never-say list, from the style guide)
                                               v
phone speaker <──WebSocket── Sarvam voice (Chaitra, for every user)

a clock in the server checks reminders every 30 s ──> tells Claude one is due ──> Dost speaks first
```

- Only the server holds the keys. The phone or browser never sees them.
- Each stage streams, so Dost starts speaking before Claude has finished writing.
- If you talk over Dost, it stops at once and remembers only what you actually heard.
- **Owner's voice.** A small open-source model (WeSpeaker, run on the server's CPU) turns about 15 s of the owner's speech into a voiceprint: 256 numbers that describe how they sound, not what they say. Each new sentence is compared with it; a different voice is not answered (in class, it is saved as the teacher). Speech under about 1 s can't be matched reliably, so a short "haa" counts as the owner's once the owner's voice has matched in that conversation. Measured on three Sarvam voices: same speaker 0.42 to 0.81, other speakers at most 0.24, threshold 0.35. Not yet measured on real phone microphones.

## Server API (for the app)

| What | How |
|---|---|
| Talk to Dost | WebSocket `/ws?user=<person id>&token=<token>` (`wss://` behind HTTPS). The token must be from a login that looks after that person; otherwise it closes with code 4003 "sign in again". The id is a person from accounts (`ajji`, `blind`, or one made at setup); a base profile name (`student`) also works, anything else means Ajji. Their language, name, Dost's name and family come from their account, on top of the profile for their kind. Pipecat's protobuf frames (`ProtobufFrameSerializer`); mic 16 kHz mono PCM in, voice 24 kHz mono PCM out; RTVI on (`client-ready` → `bot-ready`). Works with `@pipecat-ai/client-js` and `@pipecat-ai/websocket-transport`. One live conversation per profile: a new connection closes the old one with code 4002 "replaced". With no keys, it closes at once with code 4001 "key not set". |
| Set up by voice | WebSocket `/ws?setup=1` (no token; decision 40). Dost asks the language (speech-to-text detects it until one is chosen), then who will use Dost; for a blind user, their name, Dost's name, family to call, a username and a password the server makes. It learns their voice from this conversation. Server messages (RTVI `server-message`): `{"type":"setup","step":"language","value":"hi-IN"}`, `{"type":"setup","step":"kind","value":"blind"}` (for `older` or `student` the app moves to the on-screen setup), `{"type":"setup","step":"done","token":...,"person":{...}}`. |
| Messages during a conversation | `{"type":"reminder_due","id":..,"what":"..","time":"HH:MM"}` when Dost reminds (and asks again after 20 and 60 minutes without an answer, then shows "no answer"); `{"type":"reminder_closed","id":..,"result":"done"\|"later"}`; `{"type":"call","name":"..","phone":".."}` after they say yes to calling someone. Only numbers from their family list are ever sent. |
| What the page shows | `GET /api/dost/state?user=<person id>`: name, missing keys, awake, `voice_enrolled`, class recording, coming-up and done reminders. |
| Learn the owner's voice | `POST /api/voice/enrol?user=<person id>` with `Authorization: Bearer <token>` from a login that looks after that person (401 otherwise), body: a WAV file (`audio/wav`, any sample rate, about 15 s of speech; at least 8 s). Returns `{"enrolled": true, "seconds": 14.2}`, or 400 `{"error": ...}`. Saved under `private/`, never in git. |
| Forget it | `DELETE /api/voice/enrol?user=<person id>` (same token): Dost answers every voice again. |

| Sign in by voice | `/ws?setup=1&signin=1&lang=<code>`: the setup conversation, started in sign-in mode; Dost asks for the username (spelled) and password and sends the app `{"type": "setup", "step": "signed_in", "token", "person"}`. |
| Guardian setup | `POST /api/guardian/setup` with `name`, `phone`, `relation`, `username`, `password`, and the person's own `person_username` / `person_password`: makes the guardian's login, links the person, adds the guardian to their family list. Returns a token. |
| Link another person | `POST /api/guardian/link` (guardian token) with `relation`, `person_username`, `person_password`. |
| Conversation log | `GET /api/people/<id>/chats?day=YYYY-MM-DD` (default today): `{"day", "days": [...newest first], "entries": [{"at", "who": "user" or "dost", "text"} or {"at", "who": "action", "tool", "args", "result"}]}`. |
| Daily summary | `GET /api/people/<id>/summary?day=YYYY-MM-DD&lang=<code>`: `{"day", "text"}`; `text` is null when nothing was said that day; 503 if Claude can't be reached (the log still works). |

Accounts (`/api/login`, `/api/setup`, `/api/me`, `/api/people/...`) are in `server/accounts_api.py`; the app's pages are served from `server/web/`. Reminders, voiceprints, class notes and conversation logs are kept per person id under `private/`.

The server listens on `0.0.0.0`, on `$PORT` when set (e.g. Railway), otherwise 7860.

## Nothing is hardcoded

Code only reads files. To change Dost, edit these, not the code:

| File | What it holds |
|---|---|
| `server/settings.toml` | Model, voice, timings, the owner-voice threshold, and the list of profiles |
| `server/profile.toml`, `server/profile-blind.toml`, `server/profile-student.toml` | One kind of user: language, Dost's name and how speech-to-text spells it, voice, prompt |
| `server/prompts/*.md` | Dost's personality for each user, plus `shared.md`: the rules every user shares (reminders, safety) |
| `docs/spoken-kannada-guide.md` | How Ajji's family really talks, the never-say list, and the automatic word fixes |

If any of these files is broken, the server stops and names the file and the line.

## Development without Docker

```
cd server
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt      (on Linux or Mac: .venv/bin/pip)
.venv/Scripts/python fetch_model.py                (once: the owner-voice model, about 26 MB)
.venv/Scripts/python bot.py
.venv/Scripts/python -m pytest -q
```

## Safety rules Dost follows

- It never gives a dose and never diagnoses. It repeats only what the doctor said.
- It saves medicines by the user's own names for them, never chemical names.
- It never pretends: anything it can't do yet, it says so.

## License

MIT, see [LICENSE](LICENSE). Third-party parts and their licenses are listed in [NOTICE](NOTICE). To help, read [CONTRIBUTING.md](CONTRIBUTING.md); to report a security problem, see [SECURITY.md](SECURITY.md).
