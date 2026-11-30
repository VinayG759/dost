# Contributing to Dost

Thanks for helping. This is a small project, so the process is light, but a few rules protect the people Dost talks to.

## Set up

You need Python 3.11.

```
git clone https://github.com/VinayG759/dost.git
cd dost/server
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt      (Linux/Mac: .venv/bin/pip)
.venv/Scripts/python fetch_model.py                (the owner-voice model, about 26 MB)
.venv/Scripts/python -m pytest -q
```

The tests need no keys and make no network calls. They must pass before you open a pull request.
To talk to Dost, put your own Sarvam and Anthropic keys in `.env` (copy `.env.example`) and run `python bot.py`.

## The check GitHub runs on every push

| Step | What it does |
|---|---|
| `pip install -r server/requirements.txt` | The exact versions the server runs with |
| `python fetch_model.py` | Downloads the owner-voice model and checks its sha256 |
| `python -m pytest -q` | All server tests (reminders, wake word, owner voice, accounts, setup, calling family) |

## Rules

- **Read `docs/decisions.md` first.** Every product decision is there; a change must fit them, line by line.
- **Nothing hardcoded.** Words come from `server/prompts/` and `docs/spoken-kannada-guide.md`, people from profiles
  and accounts, technical values from `server/settings.toml`. Code only reads them.
- **Replace, don't add beside.** When behaviour changes, remove the old code. No extra ifs, timers or special cases
  bolted on to make something pass.
- **Every line Dost says is written live.** Never add a fixed sentence for Dost to speak.
- **Never call Sarvam or Anthropic from a test.** Tests use the committed audio clips in `server/tests/audio/` and
  fakes. A prompt change is checked with a short text probe and reported in the pull request.
- **Write the test first** for a bug fix or a feature, and do not weaken a test to make it pass.
- **No secrets and no personal data.** Never commit `.env` or anything in `private/`.
- Commit messages are short and lowercase, about 50 characters, one change each.
