# Dost: Round 2 deck (text of every slide)

The deck is built from a script into `docs/deck/dost-deck.pptx` and `docs/deck/dost-deck.pdf`. Every claim, its mark and source: `docs/deck/claims.md`. Items marked [Vinay to fill] are his decisions.

<!-- Slide number: 1 -->
Dost
Who pays: whoever cares for the user
A voice friend on the phone for older people, blind or low-vision people, and students. You call it by its name and talk in the everyday language of your home. Nobody has to touch the screen.
Children, for their parents
![preencoded.png](icon LuUsers)
Parents, for a blind child
![preencoded.png](icon LuEye)
An old-age home, for its residents
![preencoded.png](icon LuHouse)
Spoken family Kannada, not textbook
![preencoded.png](icon LuLanguages)
The user, if they earn
![preencoded.png](icon LuWallet)
Answers only its owner's voice
![preencoded.png](icon LuEar)
Price per month: [Vinay to fill]
Speaks first when a reminder is due
![preencoded.png](icon LuBellRing)
First paying customer: [Vinay to fill]
Everyday access for all · India Runs on Voice, Round 2 · Team CodeXplorers

<!-- Slide number: 2 -->
How Dost makes money
Customer
Price
![preencoded.png](icon LuHeartHandshake)
![preencoded.png](icon LuIndianRupee)
The person who looks after the user pays a monthly plan: a son or daughter for an older parent, parents for a blind child, an old-age home for its residents.
[Vinay to fill]. For comparison, Near Ones charges ?499 a month for AI check-in calls with medicine reminders (the company's own price).
Market
Path to the first paying customer
![preencoded.png](icon LuUsers)
![preencoded.png](icon LuSprout)
149 million Indians were 60 or older in 2022, about 347 million by 2050 (UNFPA). Dost is the daily help a son or daughter can't give from another city.
Gangamma's family uses it first. Then families like hers in Bengaluru, in Kannada. Named first customer: [Vinay to fill].
Running cost, our estimate from list prices: about ?1.3 per minute of talking, so about ?390 a month at 10 minutes a day. Sources: UNFPA India Ageing Report 2023; nearones-live.pages.dev; Sarvam and Anthropic price pages (30 Nov 2026).
2

<!-- Slide number: 3 -->
Phones assume you can read, type and tap
An older person who can't read the app's language, or a blind person, can't set a reminder, check what's coming up or keep track of a medicine alone.
Our first user: Gangamma, Vinay's grandmother, 26 years in Bengaluru
![preencoded.png](icon LuBellRing)

| Written Kannada | What she understands |
| --- | --- |
| aaguvudilla | agthilla |
| neevu (stranger's 'you') | nin (family 'you') |
| nodi | nodu |

Voice assistants speak the written, formal language and wait for commands. Older people understand the spoken language of their own family.
![preencoded.png](icon LuLanguages)
So a son or daughter does it for them, over the phone, every day. Or it doesn't get done.
![preencoded.png](icon LuPhone)
A friend who talks like a stranger isn't understood.
From our own user and Vinay's conversations with her (decisions 4a, 4b). The problem statements are our reasoning, from one family, not a survey.
3

<!-- Slide number: 4 -->
Dost: you talk, it remembers, it speaks first
1
2
3
4
![preencoded.png](icon LuMic)
![preencoded.png](icon LuMessageCircle)
![preencoded.png](icon LuCircleCheck)
![preencoded.png](icon LuBellRing)
Call it by name
Say it your way
It checks first
It speaks first
Gangamma's Dost is called Manasa. Until she says the name, the TV and other voices are ignored.
"naale belige sugar maatre nenpu maadu": remind me about my sugar tablet tomorrow morning.
Dost reads it back, asks one thing at a time, and saves only after her "haa" (yes).
At the time, Dost reminds her. No answer: it asks again after 20 minutes and an hour, then the family sees "no answer".
The real product is an Android app. For judging, the same Dost runs as a web page with one command (docker compose up). It never gives a dose and never diagnoses: it repeats only the doctor's instructions.
Built and tested in our Round 2 prototype (decisions 1, 10, 34, 44, 68).
4

<!-- Slide number: 5 -->
The hard part: talk like family, listen like an elder
Talks like family
Listens like an elder
![preencoded.png](icon LuLanguages)
![preencoded.png](icon LuEar)
Spoken Bengaluru Kannada, not textbook: "agthilla", not "aaguvudilla"; the family "nin", not the stranger's "neevu".
Built from Vinay's real conversations with his grandmother: a style guide, a never-say list and a word-fix table.
Every reply is written live by Claude, then checked against the list before Dost speaks. Nothing is pre-recorded.
Waits 1.1 seconds of quiet before deciding she has finished, so a pause mid-sentence doesn't cut her off.
"Haa" and "hmm" don't stop it. When she really talks over it, it stops at once.
Answers only its owner: a voiceprint from about 15 seconds of speech. Other people and the TV get no reply.
What we did not build: hearing (speech-to-text) and the voice are Sarvam's, the replies are Claude's. Ours is the layer between them that makes it sound like family and listen like one.
Our build: docs/spoken-kannada-guide.md, server/register.py, server/voiceprint.py, server/settings.toml (pause 1.1 s).
5

<!-- Slide number: 6 -->
Who it's for, and how many
Older people
Blind and low-vision people
Students
![preencoded.png](icon LuUserRound)
![preencoded.png](icon LuEye)
![preencoded.png](icon LuGraduationCap)
149 million
4.8 million
4.33 crore
Indians aged 60+ in 2022; about 347 million by 2050.
blind, plus 29.2 million with moderate or severe visual impairment (2017 estimate).
students in higher education (2021–22).
What Dost does: Reminders, calling family by relation ("maganige phone maadu"), and a daily summary for the son or daughter.
What Dost does: The whole account is set up by voice, with no screen. They choose their language at setup.
What Dost does: Class mode: Dost listens in class, then talks the day's class through with them, in the language they speak.
UNFPA India Ageing Report 2023; National Blindness and Visual Impairment Survey 2015–19 (via Indian J Ophthalmol 2022, PMC9789807); AISHE 2021–22 (PIB, 25 Jan 2024). These are the groups, not our share of them.
6

<!-- Slide number: 7 -->
What works today, and what doesn't yet
Built and tested
In progress for Round 2
Honest limits
![preencoded.png](icon LuCircleCheck)
![preencoded.png](icon LuLoader)
![preencoded.png](icon LuClock)
Reminders by voice ("yaad rakhna")
Answers only its owner's voice
Account setup by voice
Calling family by relation
Guardian's daily summary and full log
Class mode for students
Reading two medical reports and saying what changed, never what it means medically
Naming a tablet shown to the camera, matched only against the doctor's list; if two look alike, it asks for the strip
First word 2 to 3.5 seconds after she stops (phone test, 29 Nov). Our target is under 1 second.
Owner-voice scores so far come from synthetic voices only: same person 0.42–0.81, others at most 0.24.
In the web prototype, reminders speak only while the page is open. On Android they use the phone's alarms.
Our test runs, 28–29 Nov 2026 (server LATENCY log, test_voiceprint.py). The reports and tablet features are being built today (decision 36).
7

<!-- Slide number: 8 -->
Others already do parts of this

| Who | What they do | Who Dost serves that they don't |
| --- | --- | --- |
| Saathi AI | Voice companion for Indians aged 60+, in Hindi and English (its own listing) | Kannada-speaking elders, in the family's own spoken register |
| Near Ones | AI check-in calls to elderly parents with medicine reminders, ?499 a month (its own site) | Someone who wants to call Dost any time by name, on their own phone; blind users and students too |
| Voice medicine-reminder apps (MediVoice, SAHAI, Medikle) | Reminders read out in several languages (their own sites) | An elder who needs the spoken family form, pauses mid-sentence and cuts in |
| Google Gemini Live, Guided Vision | Describes what the camera sees for blind users (launched 1 Oct 2026) | We hand general seeing to it; Dost reads her reports and tablets against her doctor's list |
| Google NotebookLM | Talk with your own sources; the interactive mode is in English only | A student going over their own class that day, in the language they speak |

The one thing only Dost shows: an older woman speaking her family's Kannada to a voice that answers like family, and lets her cut in.
producthunt.com/products/saathi-ai; nearones-live.pages.dev; blog.google (Guided Vision); support.google.com/notebooklm/answer/16212820 (all checked 30 Nov 2026). Reminder apps: our search of 27 Nov.
8

<!-- Slide number: 9 -->
What Dost depends on, and the plan if it fails

| Part | Today | Price | If it gets costly or stops |
| --- | --- | --- | --- |
| Hearing (speech-to-text) | Sarvam Saaras v4 | ?0.49 a minute | AI4Bharat IndicConformer: open source (MIT), 22 Indian languages including Kannada, run on our own server |
| Voice | Sarvam Bulbul v4 Flash, voice "Chaitra" | ?2 per 1,000 characters | AI4Bharat Indic Parler-TTS: open source, has Kannada voices |
| Replies | Anthropic Claude Haiku 5.5 | $0.10 in, $0.50 out per million tokens | Sarvam 105B (?10 in, ?25 out per million tokens), or another Claude model |
| Live audio pipeline | Pipecat (open source) | Free | LiveKit Agents (open source, Apache 2.0) |
| Owner's voice | WeSpeaker (open source, on our server) | Free | Nothing outside to stop: the model runs on our own machine |

Switching is a setting, not a rewrite. Every provider and model is one line in server/settings.toml. The keys live only on our server, so a switch needs no app update.
The cost that matters: listening for the name. Streaming room audio costs about ?29 an hour, even in silence. On Android, a wake-word engine on the phone (e.g. openWakeWord, open source) listens for free; only speech after the name is sent.
docs.sarvam.ai pricing; Anthropic API pricing; github.com/AI4Bharat/IndicConformerASR; huggingface.co/ai4bharat/indic-parler-tts; github.com/livekit/agents; openWakeWord (all checked 30 Nov 2026). ?29/hour = ?0.49 × 60, our arithmetic.
9

<!-- Slide number: 10 -->
Launch plan: Gangamma first, then people like her
![preencoded.png](icon LuHeart)
![preencoded.png](icon LuUsers)
![preencoded.png](icon LuBuilding2)
![preencoded.png](icon LuEye)
Gangamma
Families like hers
Old-age homes
Parents of blind children
![preencoded.png](arrow)
![preencoded.png](arrow)
![preencoded.png](arrow)
Vinay's grandmother is our first user. Reviews of her real conversations keep correcting the style guide.
Children pay for parents. Kannada first, in Bengaluru: the family-written guide exists only for Kannada so far.
One home pays for many residents. Staff see when each resident last talked to Dost.
Through schools and groups for blind people. Setup works entirely by voice.
Super spreaders: well-connected first users who bring the next ten. For us: a resident-welfare association secretary, an old-age home manager, a teacher at a school for blind children. Names: [Vinay to fill].
Growth: each new language gets its own family-written guide and never-say list, corrected from real conversations. The Android app ships with the on-phone wake word. First 100 paying families by: [Vinay to fill].
Our plan (decisions 24, 31, 37). "Super spreaders": the masterclass for this hackathon, 25 Nov 2026.
10
