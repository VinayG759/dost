STATUS: waiting for the next Sara

# Handoff: Dost Round 2 (updated 28 Nov 2026, afternoon)

## Read first, in this order
1. `decisions.md`: every decision. **Check all work against it, line by line, before calling anything done.** New since 27 Nov: 2 (language per user), 4a (word care for Ajji only), 23 (students: interactive session, any language), 31–35 (theme, solo build, PayPal lessons, yaad rakhna, hands-free + one-time setup), 1 (Round 2 web exception + proper instructions).
2. `lessons-from-paypal.md`: 8 lessons from Fastforward's loss. Check the deck, video and repo against it too.
3. `hackathon-details.md` → "Round 2": **deadline 30 Nov, 11:59 pm, submit once.** Keep public until 2 Dec.
4. `README.md`: what the judges read; it describes the current build.

## Where we are (all committed on main, not pushed)
- **Theme: Everyday access for all.** Vinay builds alone (with Sara). One flow: **yaad rakhna** for Ajji (Kannada) and blind users (any language), plus **class mode for students** (built 28 Nov).
- **The code is finished for Round 2.** What's left is Vinay's voice test, his decisions, the PDF, the video and the push.
- **Built and tested (44 tests pass, `cd server && .venv/Scripts/python -m pytest -q`):**
  - Reminders: `server/reminders.py` (store, one JSON file per profile in `private/`), `server/yaad.py` (Claude tools + clock that makes Dost speak first). Read back, save only after yes, one question at a time.
  - Wake on name: `server/wake.py`. Asleep → drops speech without "Dost"; awake for 60 s after the last talk; a due reminder wakes it.
  - Profiles: `profile.toml` (Ajji: kn-IN, Chaitra, style guide) and `profile-blind.toml` (language auto, STT codemix, bulbul:v3 "shubh", male; `follow_language.py` switches the voice's language). Prompts: `prompts/ajji.md`, `prompts/blind.md`, `prompts/shared.md`.
  - Page `server/web/index.html`: connects by itself, no buttons; `?user=blind` picks the profile; shows "Key not set"; coming-up and done lists. Screenshots checked at 1366 and 390 px.
  - Class mode (`?user=student`): `server/classes.py` + `profile-student.toml` + `prompts/student.md`. "Dost, class shuru" → silent recording to `private/classes-student/<date>.txt`; "class khatam"; "aaj ki class samjhao" → spoken session. Text probe in Hindi worked (Devanagari in → Devanagari out, English terms kept).
  - Docker: `docker compose up` tested. No keys → page + "Key not set" (verified). With `.env` → WebRTC connected inside Docker on Windows Docker Desktop (verified in a headless browser). Not tested on Linux or Mac.
  - Own code: about 1,190 lines, over 1,000 written in Round 2.
- **Text-only probes of Claude worked** for both profiles (Kannada and Hinglish): read back, ask, save, CLOCK line.

## Not verified yet (needs Vinay's voice)
1. Full voice path for both links: wake on "Dost", ask for a reminder "in two minutes", yes, wait, Dost speaks first, "aaytu".
2. Whether STT gives Hindi in Devanagari (the voice needs it). Text probe with Latin input got Latin replies.
3. How STT spells "Dost" in Kannada; add any new spelling to `wake_words` in the profile.

## Open problems
1. **Sentence endings** (?, ., !): **A/B clips ready** in `private/voices/endings/index.html` (A = whole reply, B = sentence by sentence as the live stream sends it). Vinay listens. If B is worse, the cause is Pipecat/Sarvam splitting the text (Sarvam buffers 50 chars, splits at 150); if both are flat, it's the voice model.
2. **Replies too long** (3–4 sentences seen live before 27 Nov). Probes now give about 2. Check during the voice test before changing anything.
3. **Delay** about 1.7–1.9 s (target 0.8 s).
4. Claude once said "ಹೂಂ ಅನ್ನಿ" (stranger form). Proposed auto-fix "ಅನ್ನಿ → ಅನ್ನು": **Vinay's call**, not added.
5. The blind voice (shubh) was picked by Sara as a default. Vinay may want to choose by ear (samples in `private/voices/v3_*.wav`).

## Business finding (28 Nov)
- About ₹1.3 per minute of conversation (Sarvam STT ₹0.49/min, voice ₹3 per 1,000 chars, Haiku 5.5 $0.10/$0.50 per M tokens).
- **Listening for the name through Sarvam costs about ₹29/hour even in silence.** The Android wake-word engine on the phone is what makes a monthly plan profitable. This is in the deck.

## Left before submitting (30 Nov)
1. Vinay's voice test of both links; fix what it finds.
2. **Push to GitHub: Vinay must approve.** Then clone fresh into a new folder and run `docker compose up` there (PayPal lesson 6).
3. **Deck: draft in `docs/deck-draft.md`**, with every claim marked and sources listed. Vinay must fill in the price and the first paying customer, then it becomes a PDF (make-pdf skill). Original notes: lead with who pays (decision 24, his rule), then problem, users and how many, what it depends on (Sarvam, Anthropic, and what if they get costly or stop), launch plan. Every claim checked and marked (his rule). Competitors are in this session's notes: medicine-reminder apps are crowded (MediVoice, Med AI, Silver Saathi, SAHAI, Medikle); Gemini Guided Vision owns camera reading; NotebookLM's interactive mode is English only (Google help page; re-check the date); JunoDost is a name clash.
4. **Video (≤3 min, aim about 2:30, with captions):** a live run, never staged (PayPal lesson 3). AI voice-over: generate the voice first, Vinay picks it by ear.
5. Final line-by-line check against `decisions.md` and `lessons-from-paypal.md`.

## Waiting on Vinay
- The voice test (above).
- The "ಅನ್ನಿ" auto-fix, and whether to keep "shubh" (blind and student voice).
- The price and the first paying customer (deck slides 1 and 7).
- Listening to the sentence-ending clips.
- Approval to push to GitHub.
- Still open from 27 Nov: check the "Verb endings" section of the Kannada guide.
