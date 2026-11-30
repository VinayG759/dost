# Security policy

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately through GitHub: open the **Security** tab of this repository and choose
**Report a vulnerability**. Include what you found, the steps to reproduce it, and which commit you used.

This is a small project, so I can promise a best-effort reply, not a fixed deadline. I will say whether I can
reproduce the problem and what I plan to do. Please give me reasonable time to fix it before you share it publicly.

## What counts

Dost talks to older and blind people and holds their reminders, family phone numbers and voiceprints. Things I care
about:

- A way to sign in as someone else, reach a person your login doesn't look after, or take over an existing username.
- A way to make Dost dial a number that isn't in the person's family list.
- A way to read another person's reminders, chat log, class notes or voiceprint.
- Anything that sends a Sarvam or Anthropic key, or a person's data, to the browser or the app.
- A vulnerable dependency in `server/requirements.txt` or `mobile/package.json`.

## What does not

- Dost mishearing a word or answering in the wrong register. That is a normal bug; please open an issue.
- Known limits listed in the README and in `docs/handoff.md` (for example, a stranger saying only "Dost" can wake it).
- Findings that need you to already control the server or the phone.

## Secrets and private data

Never put a real API key, a password or anyone's personal details in an issue, a pull request or a test.
Keys live only in `.env`; people's data lives only in `private/`. Both are git-ignored.
