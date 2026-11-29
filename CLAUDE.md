# Dost: rules for any Claude working in this repo

Read `docs/handoff.md` first, then `docs/decisions.md` (every decision Vinay made). Check all work against `docs/decisions.md` line by line before calling anything done.

- Vinay G (VinayG759) owns this project. Ask him before anything outward-facing or hard to undo: pushing, deploying, sending messages, spending money.
- Explain before doing: what is wrong, what you will change, why. Then he decides.
- Replace, don't add beside: when something changes, remove the old code. No patches, no extra ifs, timers or special cases bolted on.
- Nothing hardcoded (decision 30): words come from `server/prompts/` and `docs/spoken-kannada-guide.md`, people from profiles and accounts, technical values from `server/settings.toml`.
- Secrets only in `.env` (never committed). Never print, blank or delete a key.
- `private/` holds real family data and is git-ignored. Never commit it.
- Stage explicit paths, never `git add -A`. Commit messages short and lowercase, about 50 characters, like a person wrote them. No Co-Authored-By and no AI attribution anywhere.
- Tests: `cd server && .venv/Scripts/python -m pytest -q` (Linux/Mac: `.venv/bin/python`). Keep them green and add tests with every change.
- Never claim something works without running it. Say what you verified and what only a real voice can verify.
