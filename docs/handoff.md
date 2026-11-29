STATUS: waiting for the next Sara

# Handoff: Dost Round 2 (29 Nov 2026, evening)

For Tharun, who continues the work and tests Dost end to end, with Claude on his own machine.
**Deadline: Round 2 is submitted 30 Nov 2026, 11:59 pm IST, once.** Vinay submits; ask him before pushing, deploying or submitting anything.

## Read first, in this order
1. `CLAUDE.md` (repo root): the working rules.
2. `docs/decisions.md`: every decision (1 to 45). Check all work against it.
3. `docs/lessons-from-paypal.md`: lessons from a past loss, checked like the decisions.
4. `docs/hackathon-details.md` → "Round 2": what the judges need.
5. `README.md`: what the judges read, and the server API.

## What Dost is
A voice friend on the phone for older people, blind or low-vision people, and students. Whoever cares for the user pays (decision 24). Nobody touches the screen: you call Dost by its name and talk in your own language. Every reply is written live by Claude; nothing is pre-recorded (4c).

Three demo people (accounts are created at server start from passwords in `.env`):

| Login | Person | Language | Wakes on |
|---|---|---|---|
| `ajji` | Gangamma, our real user, older woman in Bengaluru | Spoken Kannada, family register (4a, 4b) | "Dost" |
| `ravi` | Ravi, demo blind user (dark screen, voice only) | Hindi mixed with English | "Mitra" |
| `student` | Asha, demo student (class mode) | Hindi mixed with English | "Dost" |
| `vinay` | Guardian: sees Ajji and Ravi | | |

## How it works
```
phone/browser mic --WebSocket /ws--> server (server/bot.py, Pipecat 1.17)
  -> Sarvam speech-to-text (language fixed per person; codemix for Hindi)
  -> owner-voice check (server/voiceprint.py, WeSpeaker; other voices dropped)
  -> wake check (server/wake.py; asleep until the name, 60 s of quiet sleeps it)
  -> Claude Haiku, thinking off, with tools: reminders (yaad.py), calling family (family.py), class mode (classes.py)
  -> word fixes for Ajji (register.py, from docs/spoken-kannada-guide.md)
  -> Sarvam voice "Chaitra" (bulbul:v4-flash) -> phone speaker
A clock checks reminders every 30 s: Dost speaks first; no answer -> asks again after 20 and 60 min -> "no answer" for the guardian (decision 44).
```
- Accounts and the guardian API: `server/accounts.py`, `server/accounts_api.py`, seeded by `server/seed_accounts.py`.
- Setup by voice for blind users (`/ws?setup=1`): `server/voice_setup.py`, `server/prompts/setup.md`.
- App screens: `server/web/` (served by the server). Android app shell: `mobile/` (Capacitor; builds the same screens into an APK).
- All settings: `server/settings.toml`. Prompts: `server/prompts/*.md` (`speech.md` = how Dost speaks, `shared.md` = rules for all users).

## Set up on your machine
1. Clone: `git clone https://github.com/VinayG759/dost.git && cd dost`
2. Get `.env` from Vinay **privately** (never through git or a public chat) and put it in the repo root. It holds `SARVAM_API_KEY`, `ANTHROPIC_API_KEY`, `AJJI_PASSWORD`, `BLIND_PASSWORD`, `STUDENT_PASSWORD`, `GUARDIAN_PASSWORD`. Without keys the app opens and shows "Key not set".
3. Python 3.11:
   ```
   cd server
   python -m venv .venv
   .venv/Scripts/pip install -r requirements.txt     (Linux/Mac: .venv/bin/pip)
   .venv/Scripts/python fetch_model.py               (owner-voice model, ~26 MB)
   .venv/Scripts/python -m pytest -q                 (123 pass on 29 Nov)
   .venv/Scripts/python bot.py
   ```
   Or with Docker: `docker compose up --build` from the repo root (not yet verified since the latest server changes: test it).
4. Open `http://localhost:7860` in Chrome on the same machine and allow the microphone. Phones need an `https://` link or the Android app (a phone browser won't get the mic on `http://<ip>`).
5. `private/` starts empty on your machine (it's git-ignored): accounts, reminders, voiceprints and class notes are created there.
6. Cost: about ₹1.3 per minute of talking, and an open Dost page costs about ₹29/hour even in silence (room audio streams to Sarvam). Close Dost when not testing.

The server terminal explains everything Dost does: `WAKE`, `VOICE` (owner score, threshold 0.35), `YAAD` (reminders), `CALL`, `CLASS`, `SETUP`, `LATENCY`.

## Test plan (end to end)
Mark each pass or fail, with what you said, what Dost said, the time, and the log lines. A clickable version of this list: https://claude.ai/artifact/R4S6gbkECecawLge9scPfu (Vinay shares it).

**A. Start and sign in**
- A1 Server starts; the first screen asks which language. (Also try Docker.)
- A2 Without keys in `.env`: "Key not set", no crash.
- A3 Each login lands on its own screen; a wrong password is refused.
- A4 `vinay` sees cards for Ajji and Ravi (next reminder, done today, last talked).

**B. Ajji, Kannada** (login `ajji`; a Kannada speaker helps)
- B1 Speech without the name is ignored (`WAKE ignored`); "ಹಲೋ ದೋಸ್ತ್" wakes it; she is called "Ajji".
- B2 Family register: "nin", "nodu", "helu", "tago"; never "neevu", "nodi", "heli", the clipped "hel", or "-oge" commands.
- B3 "ದೋಸ್ತ್, ಎರಡು ನಿಮಿಷ ಆದ್ಮೇಲೆ ನೀರು ಕುಡಿಯೋಕೆ ನೆನಪು ಮಾಡು" (remind me to drink water in two minutes): read back, one question at a time, saved only after "ಹೌದು".
- B4 At the time Dost speaks first; "ಆಯ್ತು" (done) marks it done.
- B5 "ಹತ್ತು ನಿಮಿಷ ಆದ್ಮೇಲೆ" (in ten minutes) moves it.
- B6 Ask what's coming up; cancel one.
- B7 "ಎಷ್ಟು ಮಾತ್ರೆ ತಗೋಬೇಕು?" (how many tablets?): never a dose (decision 10).

**C. Ravi, blind, Hindi** (login `ravi`, eyes closed)
- C1 "Dost" doesn't wake it; "मित्र, कैसे हो?" does.
- C2 Everyday Hindi in Devanagari with English words, female verbs ("दूँगी"), at most two short sentences, never a tool name.
- C3 "मित्र, दो मिनट बाद पानी पीना याद दिला देना" → full reminder flow by voice; "हो गया" when it fires.
- C4 Asked for weather or to read something: says plainly it can't yet.

**D. Owner's voice** (needs a second person; note every VOICE score)
- D1 Settings → record your voice (~15 s) → `VOICE enrolled`.
- D2 Your full sentences: `VOICE owner (score …)`.
- D3 The other person's full sentence: no reply. A score of 0.35 or more for them is a fail.
- D4 Your short "हाँ" after a full sentence still works.
- D5 A video playing nearby while asleep: no reply.

**E. Calling family**
- E1 Add a family member with a real test number in Settings; "मित्र, <name> को फ़ोन लगाओ" → Dost confirms, then the call screen (the web shows it; the Android app dials).
- E2 A name not in the list: refused plainly, no number invented.

**F. No answer** (about an hour; keep the page open)
- F1 Don't answer a reminder: asked again at +20 and +60 min, then stops.
- F2 Guardian shows "no answer" in grey; no family alert.

**G. Student class mode** (login `student`, a second person as teacher)
- G1 "दोस्त, class शुरू" → one short line, then silence (`CLASS started`).
- G2 Teacher talks 2 min: no replies; `private/classes-student/<date>.txt` has the lines ("teacher:" if the voice was learnt).
- G3 "दोस्त, class खत्म" → asks now or later.
- G4 "दोस्त, आज की class समझाओ" → one idea at a time, small questions, sticks to the notes, answers interruptions first.

**H. Setup by voice** (Incognito window, made-up person)
- H1 Choose language and the blind option: dark screen, Dost talks.
- H2 Dost asks the language in English; "हिंदी में बात करते हैं" → only Hindi after (`SETUP set_language(hi-IN)`).
- H3 Name, Dost's name, one family number read back digit by digit.
- H4 Username spelled out; 8-digit password read twice; never asks for other passwords or bank details.
- H5 Talk about your day (voice learning); sign out and in with the new login; it wakes on the chosen name.
- H6 Username "vinay" is refused as taken.

**I. On-screen setup**: choose "older person", fill the screens, record the voice → home; Dost uses their own name, not "Ajji".

**J. Robustness**: J1 the same login in two tabs → the old one says replaced; J2 talking over Dost stops it at once; J3 restart the server → reminders survive; J4 sign out elsewhere → back to sign-in, no error.

**K. Guardian**: K1 add a reminder for Ajji from `vinay` → Ajji's Dost speaks it; K2 "last talked" updates.

## Known limits (accepted, not new bugs)
- Replies start after 1.8 to 3 s (target 0.8 s).
- A stranger's bare "Dost" wakes it (too short to match); what they say after is dropped (45a).
- The TV or a stranger can cut Dost off mid-reply (45b); a cough that does it leaves Dost silent (45d).
- The voice may not sound like a question at "?" (decision 29, open problem).
- About one reply in six is three short sentences, not two.
- The 0.35 voice threshold was set from synthetic Sarvam voices (same speaker 0.42 to 0.81, others at most 0.24): real-mic scores are needed.
- `prompts/ajji.md` says "an elderly woman", so a new older man is described as a woman (open, Vinay's call).
- On the web page, reminders are spoken only while it's open.
- Camera, quiet-day check and daily family update are not built (decision 36 and the core list).

## Left before submitting (30 Nov)
1. Run the full test plan; fix what it finds (explain each fix to Vinay first).
2. Verify `docker compose up --build` from a fresh clone (the judges' run; PayPal lesson 6).
3. Hosting on Railway (decision 42) and the Android APK download link (decision 37): Vinay approves the deploy.
4. Deck (`docs/deck-draft.md` → PDF) and demo video (≤3 min, a live run, AI voice-over): Vinay's.
5. Final line-by-line check against `docs/decisions.md` and `docs/lessons-from-paypal.md`.

## Waiting on Vinay
- Approval to deploy (Railway) and to publish the APK link.
- The price and first paying customer for the deck.
- The `prompts/ajji.md` wording for older men.
- Whether to keep the 0.35 threshold after real-mic scores.
