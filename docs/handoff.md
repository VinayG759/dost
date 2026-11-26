STATUS: taken over 26 Nov 2026

# Handoff: Dost (written 26 Nov 2026)

## Read first, in this order
1. `decisions.md`: every decision (rules 1–25 plus 4a–4e on how Dost talks). **Check all work against it, line by line, before calling anything done.**
2. `hackathon-details.md`: rounds, dates, scoring. **Round 2: Fri 27 Nov → Mon 30 Nov end of day**, a new shared problem statement (may not be Dost). Results 3 Dec. Finale 13 Dec, Scaler campus, Electronic City.
3. `prompt-submission.txt`: the submitted prototype spec.
4. `spoken-kannada-guide.md` and `dost-scripts.md`: how Dost talks (family register, "Ajji", never-say list). Vinay's ear is final; Sarvam tidies speech.
5. `research-latency-interruptions.md`, `research-voice-providers.md`, `masterclass-notes.md`.
6. `research-spoken-register.md`: Vinay's post-hackathon deep-dive topic (not for now).

## Where we are
- Round 1: all three activities passed. Scores after 26 Nov.
- Sarvam API key in `.env` (git-ignored) and **tested**: Saaras v3 transcribes Kannada (send WAV, not WhatsApp .mpeg; REST max ~30 s per request, so split longer audio).
- Recordings and `private/` are git-ignored (public repo).
- Machine: Node 24, npm 11, Python 3.11 with faster-whisper (useless for Kannada). No Android SDK or adb installed.

## Next
1. **Wait for the Round 2 problem statement (27 Nov)** before app-specific work. Build only what's useful either way until then.
2. Voice core (reusable): speech in → LLM → speech out in Kannada, family register, scripts, latency and interruption handling, recorded test set.
3. Listening test with Gangamma; then the Android app, starting with medicine time + "Idu sarina?".

## Waiting on Vinay
- ~~An LLM key~~ Done 26 Nov: ANTHROPIC_API_KEY in `.env`, verified (models list works; claude-opus-5-5, sonnet-5-5, haiku-5-5 available). Billing/credits not yet tested with a real request.
- An Android phone for testing (Expo Go app), or Android Studio for an emulator.
- **Architecture decision:** does the live voice loop run on a small server the phone streams to, or does the phone call the services directly? Explain the trade-off first.
- Script review in `dost-scripts.md`, especially Claude-written family forms: iddya, malko, alladsbeda, heLidde.
- Open answers: "aagaithe" (Bengaluru "aagaite", or misheard?); drop Dost's "not taking tablets properly" guess?; is "Ravi" the son's real name?
- Uncommitted docs: masterclass notes, guide, scripts, decisions, research-spoken-register, `.gitignore`, this handoff.
