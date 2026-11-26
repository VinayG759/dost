STATUS: waiting for the next Sara

# Handoff: Dost (written 27 Nov 2026, just after midnight)

## Read first, in this order
1. `decisions.md`: every decision (1–30, plus 4a–4e). **Check all work against it, line by line, before calling anything done.** Changed today: 4c (every line generated live by the model, nothing hardcoded), new 26–30 (server in the middle, live streaming, interruptions, Chaitra voice, nothing hardcoded in code).
2. `hackathon-details.md` → "Round 2" section: **the brief and rules are in. Deadline 30 Nov, 11:59 pm, submit once.** Docker-compose, starts without keys ("key not set"), ~300+ lines of own code, ≤3 min YouTube demo, text-heavy PDF deck (problem, users and how many, dependencies and what if they get costly/stop, launch plan), optional live link. Keep public until 2 Dec.
3. `spoken-kannada-guide.md`: the style the model follows (read by the server at startup). New today: "Verb endings" section (Claude's draft, Vinay to check) and the "Auto-fix" table the server reads.
4. `research-latency-interruptions.md` → "Measured on Vinay's laptop" at the end: real numbers.

## Where we are
- **Live voice loop works on the laptop** (`server/`): browser mic → Sarvam live speech-to-text (Kannada) → Claude Haiku 5.5, thinking off → auto-fix filter → Sarvam voice → speaker. Pipecat 1.17, Python 3.11 venv in `server/.venv` (git-ignored).
  - Run: `cd server && .venv/Scripts/python bot.py -t webrtc`, open http://localhost:7860/client. Log goes wherever you redirect it (we used `private/bot.log`, git-ignored).
  - Tests: `cd server && .venv/Scripts/python -m pytest -q` (8 pass).
- **Nothing hardcoded (decision 30):** `server/settings.toml` (model, voice, pace, 0.35 s rule), `server/profile.toml` (Ajji, Bengaluru, kn-IN, family, which guide sections), `server/dost-prompt.md` (personality and safety rules, no example sentences), style and auto-fix from the guide. `config.py` refuses to start and names the bad line if any file is broken.
- **Voice: bulbul v4-flash `chaitra_kn_conversation`, pace 1.0.** Vinay: "the voice is perfect". 45 samples in `private/voices/index.html`.
- **Delay: typically 1.7–1.9 s** from her last word to Dost's voice (target 0.8 s). Claude ~0.7 s, voice ~0.5 s, the rest is speech-to-text and turn detection.

## Open problems (in Vinay's words first)
1. **"The voice is not able to properly deliver question mark endings, '.' endings and exclamations."** Not investigated yet. Unverified hypotheses to test, not facts: (a) Pipecat splits the reply sentence by sentence and sends each to Sarvam separately, which may flatten the ending; (b) bulbul v4-flash's intonation for Kannada "?" may be weak; (c) Claude's punctuation itself. First step: generate the same question and statement through Sarvam's REST API (whole text) versus the live stream, and let Vinay hear the difference.
2. **Replies too long:** 3–4 sentences where we want 1–2.
3. **The long sentence:** Vinay said Dost was quiet through a long sentence. The log shows either (a) the 23:51 sugar/rice sentence, where Dost waited on purpose and then replied, or (b) something after 23:52:34 that the server never heard. Ask him which.
4. **Server crashes without keys**; the Round 2 rules need "key not set" instead.
5. "Haa/hmm" handling is by duration (0.35 s), not a word list; TV and other voices still interrupt (needs owner-voice, rule 17).

## Waiting on Vinay (Round 2, decide first, in this order)
1. **Extend Dost or a new idea?** Sara recommends extending Dost.
2. **Clash with decision 1** (Android app, "not a website or PWA"): judges start the app with docker-compose, which can't run an Android app. Sara recommends: Round 2 prototype = a web page the phone's browser opens, served by our Docker server; Android stays the real product and finale build. His call; update decision 1 if he agrees.
3. **The one core flow.** Sara's proposal (theme: Healthcare access): Ajji tells Dost her medicines in her own words (instead of typing into a reminder app) → Dost fills the schedule and reads it back → at medicine time Dost speaks first and she answers by voice → her son sees what was taken. **Do a competitor check before locking it** (his hackathon rules); say plainly if it's crowded.
- Also: check the "Verb endings" section of the guide; is "never hardcode" a rule for every project (if yes, add to his global CLAUDE.md)?

## Then
- Plan the 3-day build with his two teammates using the Sara method (plan table, worktrees, briefs). The deck leads with who pays (his rule), even though the form doesn't ask.
