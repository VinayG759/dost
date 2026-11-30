# Dost Round 2 demo video: blueprint

For whoever shoots, records and edits the Round 2 video (Vinay and Tharun). Replaces the earlier plan built around a full demo with Ajji (decision 66). The Round 2 judging criteria still need to be added here and checked against this plan once Vinay shares them again.

**The video in one line:** a voice friend that talks to older, blind and student users the way their own family talks, and listens the way they talk; shown in short real-life scenes, one live run of the core flow, and what we built to make it work.

**Length: 2:50 at most (hard limit 3:00).** English captions on everything.

## What the video must prove

| # | Point | Why it's in |
|---|---|---|
| 1 | What Dost does, for whom, and who pays, in the first 15 seconds | Vinay's rule; decision 24 |
| 2 | The core insight from real life: older people don't follow textbook Kannada, and a stranger's polite voice feels foreign | Masterclass: a lived insight, not a report statistic |
| 3 | **What we built that others won't have**: Dost speaks family Kannada and listens the way older people talk | PayPal lesson 2: lead with what's ours alone |
| 4 | The product working, live: one reminder set and kept by voice | The brief ("showing the product working"); PayPal lesson 3 |
| 5 | Why voice: typing, tapping and forms are the barrier for these users | The brief; masterclass "why voice" |
| 6 | Three users, one Dost: older, blind, student | Theme "Everyday access for all"; decision 31 |
| 7 | How it's built, real numbers, and one honest limit | LensCart rule: show the core tech, proven |
| 8 | How it reaches people: the family pays, the price per minute, the first users | Masterclass: distribution; decision 24 |

## The honest line on "understanding"

Sarvam's speech-to-text turns speech into text; we didn't build a speech model. Never say "our model understands old people's speech". Say what is ours:

- **Dost speaks their language the way their family does.** Written Kannada sounds like a stranger or a government office. Dost uses spoken Bengaluru Kannada in the family register, from Vinay's own role-play with his grandmother (decisions 4a, 4b, 4d).
- **Dost listens the way they talk.** It waits through long pauses, ignores "haa" and "hmm", lets them cut in, answers only its owner's voice, asks one question at a time, reads everything back, and never guesses a time.

## Our hard work, as the video shows it

These are the beats that should impress. Each one is real and in the code.

| What we did | Show it as | Source in the repo |
|---|---|---|
| **Written vs spoken Kannada.** Dost says "ಆಗಲ್ಲ / agthilla", not the textbook "aaguvudilla"; "ಮಾಡ್ತೀನಿ / maadthini", not "maaduttene" | Split screen: textbook word struck out → spoken word, with Dost saying it | `docs/spoken-kannada-guide.md`, "Standard → spoken" |
| **Family, not a stranger.** "nin / nodu / helu", never "neevu / nodi / heli". Never "maadoge", an elder-to-younger command that is rude from Dost | Three word cards flip from stranger to family | Decision 4b; "Never say" list |
| **A safety net under Claude.** Before Dost speaks, a word-fix table swaps any stranger or bookish word that slips through (ನೀವು → ನೀನು, ದಯವಿಟ್ಟು dropped) | Text typed out, two words flip in place, then Dost speaks | `server/register.py`; "Auto-fix" table |
| **Built from a real voice.** Vinay recorded how he talks to Gangamma; the guide came from his corrections, line by line | Vinay on camera, or a waveform with the line "from my own conversations with my grandmother" | Decision 4d |
| **Patience.** Waits 1.1 s of quiet before replying, because older speakers pause mid-sentence; "haa" and "hmm" don't cut Dost off | A slow sentence with a pause; the status chip stays on "Listening" | Decisions 28, 52; `settings.toml` |
| **Only its owner.** Learns the owner's voice from about 15 s of speech; other voices get no reply. Measured: same person 0.42–0.81, others at most 0.24, threshold 0.35 | Two people speak; Dost answers one; the scores appear on screen | Decision 17; `server/voiceprint.py` |
| **One question at a time, read back, saved only after yes** | The live reminder run | Decision 34; `prompts/shared.md` |
| **Never guesses.** An unclear or past time is asked again, never assumed | One line in the voice-over | `server/reminders.py` |
| **Mixed speech, the way India talks.** Hindi in its own script with English words kept ("बिजली का bill") | Caption showing the transcript as it arrives | Decision 2; Sarvam codemix |
| **Setup without a screen.** A blind user sets up the account by voice: numbers read back digit by digit, a password made and read out twice, the voice learnt from the conversation | Short live cut, eyes closed | Decision 40; `server/voice_setup.py` |
| **Calm, not alarming.** No answer: asks again after 20 min and 1 hour, then "no answer" for the family; never panics them | Card with two timestamps; the guardian's grey "no answer" | Decision 44 |
| **Nothing pre-recorded.** Every word Dost says is written live by Claude | One line, with the pipeline diagram | Decision 4c |

## Timeline (2:50)

| # | Time | Scene | Picture | Sound |
|---|---|---|---|---|
| 1 | 0:00–0:14 | **Cold open: morning** (cinematic) | An older person's hands by a window at dawn: tea, a tablet strip. The phone on the table lights up | Dost's real voice, a reminder in family Kannada (captioned). No music under it |
| 2 | 0:14–0:24 | **One line** | Title on plum (#5E2D5E): "Dost. A voice friend for people who can't type or tap." Then "Their family pays." | Voice-over 1 |
| 3 | 0:24–0:48 | **The insight** | Vinay on camera (or his photo with Gangamma, if he agrees), then a phone screen full of forms and tiny buttons | Vinay's voice-over 2: the insight in his words |
| 4 | 0:48–1:22 | **What we built: talking like family** | Split screens and word cards (table above), then Dost saying a spoken line | Voice-over 3, with Dost's real lines between |
| 5 | 1:22–1:40 | **What we built: listening their way** | Pause demo; two-voice demo with the scores; status chip | Voice-over 4 |
| 6 | 1:40–2:15 | **Live: a reminder, kept** | Phone screen recording plus a camera on the phone. Nobody touches it | Live, captioned. Voice-over 5 only in the time-jump card |
| 7 | 2:15–2:35 | **Three people, one Dost** (cinematic plus live) | Blind user's kitchen; a student's classroom; a son at work reading the summary | Live Dost lines, voice-over 6 |
| 8 | 2:35–2:50 | **How it's built and how it reaches people** | Pipeline diagram, three numbers, end card with links | Voice-over 7 |

## Scene by scene

### 1. Cold open: morning (0:00–0:14)

- **Shots:** (a) close-up, window light on a steel tumbler of tea and a tablet strip; (b) the phone on a cloth, screen lights up with Dost's circle; (c) the hand picks up the strip.
- **Who:** an older family member's hands, or any willing elder (face optional). Ajji does not have to appear (decision 66).
- **Sound:** a real reminder Dost spoke during a live test, recorded from the phone (screen recorder with device audio). Example of what it should mean: "Ajji, it's time for your sugar tablet, the small white one. Taken it?" Caption it.
- Small label in the corner: **"Re-enactment. Dost's voice is a real recording."**

### 2. One line (0:14–0:24)

**Voice-over 1:**
> Dost is a voice friend on the phone for older people, blind people and students. You just talk to it, in your own language. Their family pays for it.

### 3. The insight (0:24–0:48)

**Voice-over 2** (Vinay's own story; he rewrites it in his words, and every fact in it is his):
> My grandmother has lived in Bengaluru for twenty-six years. Voice assistants talk to her in textbook Kannada, politely, like a stranger at a government office. She doesn't follow it. She understands the Kannada we speak at home. So I built a voice that talks to her like her grandson does.

Picture: Vinay, then a phone screen with forms, a keyboard and small buttons, then the same phone with only Dost's circle.

### 4. What we built: talking like family (0:48–1:22)

Three quick graphics, each followed by Dost really saying the spoken form (recorded from the live build):

1. **Written → spoken:** "aaguvudilla" struck out → "**agthilla**"; "maaduttene" → "**maadthini**".
2. **Stranger → family:** "neevu → **nin**", "nodi → **nodu**", "heli → **helu**". A fourth card: "maadoge" with a red line: "an elder's command: rude from Dost".
3. **The safety net:** a sentence types out with "ನೀವು" in it; the word flips to "ನೀನು" before Dost speaks. Caption: "A word-fix table checks every sentence before Dost says it."

**Voice-over 3:**
> Claude writes every reply live; nothing is pre-recorded. But we taught it how her family really talks: spoken Kannada, not written, and "nin", not the stranger's "neevu". A style guide built from my own conversations with my grandmother, a never-say list, and a word-fix table that catches any stranger's word before Dost speaks.

### 5. What we built: listening their way (1:22–1:40)

- **Pause shot:** someone speaks slowly with a long pause mid-sentence; the chip stays on "Listening" and Dost waits.
- **Two-voice shot:** two people speak to the same phone. Dost answers its owner and ignores the other. Overlay the real `VOICE` scores from the server log for both.

**Voice-over 4:**
> And it listens the way they talk. It waits through long pauses. "Haa" and "hmm" don't cut it off. It learns its owner's voice in fifteen seconds and doesn't answer anyone else: the TV, a visitor, or a teacher in class.

### 6. Live: a reminder, kept (1:40–2:15)

**Real and unedited apart from trimmed silences and one labelled time jump.** Vinay or Tharun speaks (any Kannada speaker; Ajji is not needed). Record the phone screen with device audio and microphone, and film the phone from the side.

| Beat | Said | Caption | Dost should |
|---|---|---|---|
| a | ದೋಸ್ತ್, ಎರಡು ನಿಮಿಷ ಆದ್ಮೇಲೆ ನೀರು ಕುಡಿಯೋಕೆ ನೆನಪು ಮಾಡು | Dost, remind me to drink water in two minutes | Read it back, ask one thing (once or daily?) |
| b | ಒಂದ್ ಸಲ ಅಷ್ಟೇ / ಹೌದು | Just once / Yes | Save it only after the yes |
| — | *Card: "2 minutes later"* | | |
| c | (phone on the table; nobody speaks) | | Speak first, in family Kannada |
| d | ಆಯ್ತು | Done | Mark it done |

**Voice-over 5** (over the "2 minutes later" card only):
> When it's time, Dost speaks first. No answer? It asks again after twenty minutes and an hour, then quietly tells the family "no answer". Never an alarm.

### 7. Three people, one Dost (2:15–2:35)

Three cinematic moments of about 6 seconds each, each with one real Dost line recorded from the live build:

- **Blind user, kitchen:** eyes closed, the phone on the counter. "मित्र, बिजली का bill कल याद दिला देना" → Dost reads it back. Caption shows the mixed Hindi transcript.
- **Student, classroom:** the phone face-up on a desk while a teacher talks; the chip says Dost is quietly recording. Then at home: "दोस्त, आज की class समझाओ" → Dost explains one idea and asks a small question.
- **Son at work:** a laptop or phone with the guardian view: the day's summary and "Last talked 9:41".

**Voice-over 6:**
> A blind user sets up the whole account by voice: no screen at all. A student lets Dost listen in class, then talks the lesson through. And the family sees how the day went, without a single phone call.

### 8. How it's built and how it reaches people (2:35–2:50)

Diagram (one line, animated left to right): phone mic → our server → Sarvam speech-to-text → owner-voice check → Claude → word-fix → Sarvam voice → phone.

Three numbers on screen (all ours, measured):
- **2 to 3.5 seconds** to the first word (honest limit: the target is under 1 s; phone test 29 Nov: 1.75–3.6 s)
- **About ₹1.3 per minute** of conversation
- **0.42–0.81 vs ≤0.24**: owner-voice scores, same person vs anyone else

**Voice-over 7:**
> Sarvam hears and speaks, Claude thinks, and our server holds it together: the family Kannada, the owner's voice, the reminders. About a rupee and a half a minute. It still takes two to three seconds to answer; we're making it faster. Children pay for their parents. Dost is an Android app.

End card (5 seconds): GitHub link · APK link (if Vinay approves) · "Everyday access for all".

## Cinematic shots: how to shoot them

- **Camera:** any recent phone, 4K or 1080p at 24 fps, locked on a small tripod or resting on books. Slow pushes only; no shaky handheld.
- **Light:** window light in the morning or late afternoon, from the side. No overhead tube light. A white sheet on the shadow side softens faces.
- **Colour:** warm sand and plum tones to match the app (decision 49); grade the clips a little warm.
- **Sound:** the cinematic shots carry only Dost's real recorded voice, room tone and, under the titles, very low music. Never invent a Dost line or re-voice one.
- **Label every re-enactment** in the corner: "Re-enactment. Dost's voice is a real recording."
- **People:** use family or friends who agree to appear; hands-only works for the older and blind characters. Faces and names of real family on a public video are Vinay's call.
- **Props:** a tablet strip, a steel tumbler, a school notebook, a kitchen counter. Keep any real medicine name or phone number out of frame.

## Production order

1. **Write and record the voice-over first** (Vinay's rule). Generate short test clips of 2–3 AI voices (including Vinay's ElevenLabs clone); Vinay picks by ear. Decision 4d rules out cloning only for Dost's own voice, not the voice-over.
2. **Record Dost's real lines** from the live build on the phone (screen recorder with device audio), for scenes 1, 4 and 7. Keep the raw files.
3. **Shoot the live run** (scene 6) in one take: rehearse once, then record. Keep every take.
4. **Shoot the cinematic scenes** to the voice-over's timing.
5. **Make the graphics** (word cards, diagram, numbers) in the app's colours, flat, no sparkles or gradients.
6. Edit, caption, export 1080p.

## Edit checklist

- [ ] 2:50 or less; never over 3:00.
- [ ] English captions for every line, including Dost's Kannada and Hindi; uploaded as a caption file and burned in.
- [ ] Every time jump and speed-up labelled; every re-enactment labelled.
- [ ] No Dost reply edited, reordered or re-voiced. Only silences trimmed.
- [ ] No password, real phone number, medicine name or notification on screen.
- [ ] Voice-over never talks over Dost.
- [ ] Watch it on a phone with the sound off: the captions alone tell the story.

## Upload

- YouTube, unlisted or public. Title: "Dost: a voice friend that talks like family (Round 2 demo)".
- Description: the one line, GitHub link, APK link, "Every reply is generated live; re-enactments and time jumps are labelled."
- Upload the .srt caption file. Watch it in a private window before submitting.

## Claims in the video, checked

| Claim | Status | Source |
|---|---|---|
| Every reply written live by Claude; nothing pre-recorded | True | Decision 4c |
| Spoken, family-register Kannada; never-say list; word-fix table before speaking | Built | `docs/spoken-kannada-guide.md`, `server/register.py` |
| Built from Vinay's own conversations with his grandmother | Vinay's own claim; he confirms the wording | Decision 4d |
| "Lived in Bengaluru for twenty-six years" | From the guide | `spoken-kannada-guide.md`, findings |
| Waits 1.1 s through pauses; "haa"/"hmm" don't interrupt | Built | Decisions 28, 52 |
| Owner voice in about 15 s; same person 0.42–0.81, others ≤0.24 | Measured on synthetic voices only. **Re-measure on the phone before the shoot and use those numbers** | Decision 17; `test_voiceprint.py` |
| Asks again after 20 min and 1 h; "no answer"; never alerts over one miss | Built | Decision 44 |
| A blind user sets up the whole account by voice | Built and phone-tested 29 Nov | Decision 40 |
| Class mode listens, then explains | Built | Decision 23 |
| Family sees a daily summary | Built | Decision 48 |
| 2 to 3 s to the first word | Phone test 29 Nov: 1.75–3.6 s, median about 3.1 s; use the number from the shoot day | `private/phone-test.log`, server `LATENCY` log |
| Owner-voice scores on screen | **No real-mic scores exist yet**; record two real people on the day, or drop the numbers | Decision 17 |
| About ₹1.3 per minute | Our calculation from Sarvam and Anthropic prices, 28 Nov; recheck prices | Handoff, business finding |
| "Children pay for their parents" | Our business model, not yet a paying customer; say it as the plan | Decision 24 |
| APK link | **Needs Vinay's approval** | Decision 37 |

## Open for Vinay before the shoot

1. Paste the Round 2 judging criteria and submission screenshots again; check this plan against them.
2. Who appears on camera: Vinay telling the insight himself (recommended), and which elders and helpers for the cinematic shots.
3. Gangamma's photo or name in a public video: yes or no.
4. Pick the voice-over voice by ear.
5. Approve the APK link on the end card.
