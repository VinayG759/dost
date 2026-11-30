# Dost Round 2 demo video: blueprint

For whoever records and edits the Round 2 video (Tharun and Vinay). Everything needed to shoot, cut and upload it is here.

**The video in one line:** Ajji sets up Dost by talking in Kannada, signs back in by talking, and gets a reminder set and kept, all hands-free; the voice-over then shows what her family sees and who else Dost is for.

## The rules this video follows

| Rule | Where it comes from |
|---|---|
| 3:00 at most. **Aim for 2:30.** | Judges' brief; PayPal lesson 5 (2:59 with no captions lost marks) |
| **English captions burned in or uploaded**, including translations of every Kannada line | PayPal lesson 5; judges may analyse videos with AI |
| **Open with the moment only Dost has:** Ajji speaking everyday family Kannada and Dost answering like family | PayPal lesson 2; decisions 4a, 4b, 4e |
| **Everything live and real.** Real voice, real Claude, real Sarvam, nothing pre-recorded or staged. If something isn't built, say so; never fake it | PayPal lesson 3; decision 4c |
| Waiting time may be trimmed, but **never change or reorder what Dost said.** Mark every jump on screen ("2 minutes later", "sped up 2x") | PayPal lesson 3 |
| Show the Android app, say what a web page can't do, and give the APK download link | Decision 37 |
| Theme is **Everyday access for all**: show the whole Dost and every user group, with the reminder flow as the one core flow done well | Decisions 31, 34 |
| Hands-free: nobody touches the phone during the conversation | Decision 35 |
| Don't show the camera, reading reports or tablets: postponed to the finale | Decision 36 |
| Every claim in the voice-over is checked before upload (table at the end) | PayPal lesson 4 |
| Voice-over is AI; Dost's voice is Sarvam "Chaitra" (never a clone of Vinay's voice) | Handoff; decision 4d |

## The cast

| Role | Who | Notes |
|---|---|---|
| Ajji (Gangamma) | Gangamma herself if she agrees, or a Kannada-speaking family member playing her | Real first name and face on a public video: Vinay's call (decision 25 covers the repo, not the video) |
| Her grandson (guardian) | Vinay | Shown only on the PC screen, plus one phone call that rings him |
| Voice-over | AI voice, English | Calm, warm, not salesy. Script below |

## Before recording (the morning of the shoot)

1. Pull `main` on the laptop. Run the tests: `cd server && .venv/bin/python -m pytest -q` must pass.
2. **Start from no accounts**, so setup is real: stop the server, move `private/*` into a `private/backup-<time>/` folder, start the server (`.venv/bin/python bot.py`). Only the four ready-made logins come back.
3. Phone: install the latest debug APK; clear the app's data (`adb shell pm clear in.dost.app`); `adb reverse tcp:7860 tcp:7860`. The app keeps the screen on while open (decision 61).
4. Phone settings: volume at about 70%, Do Not Disturb on (no WhatsApp pop-ups in the recording), notifications from other apps hidden.
5. Add Vinay's real number as the family member during setup, so the call in scene 4 really rings his phone.
6. Quiet room, no TV (Dost answers only its owner, but a TV can still cut it off, decision 45b).
7. **Recording tools:**
   - Phone: Android's screen recorder with **"Device audio and microphone"**, so both Ajji and Dost are heard.
   - Laptop: OBS (or any screen recorder) for the guardian view at `http://localhost:7860/#guardian`, 1080p.
   - A second phone or camera filming Ajji with the phone in her hand, for the opening and two cut-aways. Optional, but the opening needs a real face and voice.
8. Rehearse the whole run once without recording. Then record the real take. Keep every take; cut from the best real one.

**Known quirks to plan around (from the 29 Nov phone tests):**
- Speech-to-text sometimes drops the first word. If Dost doesn't wake on "ದೋಸ್ತ್", say it again ("ದೋಸ್ತ್, ದೋಸ್ತ್, …"), as people naturally do.
- Replies start 2 to 3.5 seconds after the last word. Trim the silence in the edit; never speed up Dost's voice.
- Cutting in on Dost mid-sentence was tuned on 29 Nov but not yet tried on the phone. Rehearse scene 3c; if it doesn't work, drop that beat rather than fake it.
- If Dost ever stops hearing, close and reopen the app. Don't show that in the video; re-take the scene.

## Timeline (target 2:30, hard stop 3:00)

| # | Time | Scene | On screen | Audio |
|---|---|---|---|---|
| 1 | 0:00–0:12 | **Hook: Ajji and Dost** | Ajji in her chair, phone in hand. Close-up of the phone: Dost's circle and rings moving as she speaks | Ajji and Dost, live (lines below) |
| 2 | 0:12–0:22 | **Title** | "Dost: a voice friend for people who can't type or tap" · theme "Everyday access for all" | Voice-over 1 |
| 3 | 0:22–1:00 | **Setting up by voice** | Phone screen recording: the setup chat filling in, the status chip ("Listening", "Thinking…"), then the home screen | Ajji and Dost live, voice-over 2 over the sped-up middle |
| 4 | 1:00–1:12 | **Signing back in by voice** | App reopened, "already have an account?", username spelled, signed in | Live, short |
| 5 | 1:12–1:58 | **The core flow: a reminder, kept** | Home screen: wake, reminder read back and saved; "2 minutes later" Dost speaks first; Ajji says done; dose question refused; call to her grandson | Live, voice-over 3 in two short gaps |
| 6 | 1:58–2:18 | **What the family sees** | Laptop: guardian setup (sped up), the day's summary, the full log with Dost's actions | Voice-over 4 |
| 7 | 2:18–2:30 | **Not only Ajji** | Quick cuts: a blind user's screen (same app, all by voice); a student's class mode | Voice-over 5 |
| 8 | 2:30–2:40 | **How it's built, and the links** | Pipeline diagram (one line), GitHub link, APK link, "Try it: docker compose up" | Voice-over 6 |

## Scene by scene

Ajji's lines are the ones from the test plan in `docs/handoff.md` where possible; a Kannada speaker checks every line before the shoot. **Dost's words can't be scripted: every reply is written live (decision 4c).** The "Dost answers" column is what it should mean, not what it will say.

### 1. Hook (0:00–0:12)

Ajji, already signed in (film this last, after scene 5, so her account exists):

| Ajji says | Caption | Dost answers (meaning) |
|---|---|---|
| ದೋಸ್ತ್, ಹೇಗಿದ್ದೀಯ? | Dost, how are you? | Warm hello, calls her "Ajji", asks about her day, in family Kannada ("nin", "helu", never "neevu") |

Hold on Dost's reply for its first sentence, then cut. No voice-over over Ajji.

### 2. Title (0:12–0:22)

Title card on the plum background (#5E2D5E), white text.

**Voice-over 1:**
> Millions of older people in India can't use an app that wants typing, tapping and forms. Dost is a friend they just talk to, in their own language. This is Gangamma, in Bengaluru. She sets it up herself, by talking.

### 3. Setting up by voice (0:22–1:00)

Fresh app, no account. The app opens straight into Dost speaking (decision 40). Record the whole setup; in the edit keep the first two exchanges and the last one at normal speed, and speed up the middle 2x with a small "sped up 2x" label.

| Step | Ajji says | Caption | Dost (meaning) |
|---|---|---|---|
| Language | ಕನ್ನಡ. | Kannada. | Switches to Kannada for good |
| Who it's for | ನನಗೇ. | For me. | Asks gently whether she can see the screen well, then whether to carry on by talking or on the screen |
| By voice | ಮಾತಾಡ್ಕೊಂಡೇ ಮಾಡೋಣ. | Let's do it by talking. | Asks her name |
| Name | ಗಂಗಮ್ಮ. | Gangamma. | Asks what she'll call it |
| Dost's name | ದೋಸ್ತ್ ಅಂತಾನೇ. | Just "Dost". | Asks who in the family to call |
| Family | ನನ್ ಮೊಮ್ಮಗ ವಿನಯ್… (gives his number) | My grandson Vinay… | Reads the number back in small groups, asks if it's right |
| Login | (agrees to the username Dost spells out) | | Reads an 8-digit password slowly, twice |
| Voice learnt | (chats about her day for ~15 s) | | **"Your account is set up, we can talk now"**, then the home screen opens (decision 62) |

**Voice-over 2** (over the sped-up middle):
> No forms. Dost asks one thing at a time, reads every number back, and makes her a password. While they chat, it learns her voice, so later it answers only her.

Blur the password digits on screen and mute them in the audio. (Never show the real password.)

### 4. Signing back in by voice (1:00–1:12)

Settings → Sign out. The sign-in screen has **"Say it instead"**: one tap there (the only touch in the video, shown as such), and Dost asks for the login by voice, in Kannada. Keep this short: Ajji's two answers, then the home screen.

| Ajji says | Caption | Dost (meaning) |
|---|---|---|
| (spells the username) | (her username) | Spells it back, asks if it's right, asks for the password |
| (says the password) | (password muted and blurred) | "You're signed in" → home screen |

(Alternative with no touch at all: on a phone where the app was never set up, the opening voice conversation asks "new, or already have an account?" and she answers ನನ್ಗೆ ಅಕೌಂಟ್ ಇದೆ, "I already have an account".)

On-screen text: "Signed in by voice: no typing."

### 5. The core flow: a reminder, kept (1:12–1:58)

The home screen is visible the whole time: the status chip changes from "Waiting for its name" to "Listening", "Thinking…" and "Talking", and the rings move when she speaks. **Nobody touches the phone.**

| Beat | Ajji says | Caption | Dost (meaning) |
|---|---|---|---|
| a. Wake + ask | ದೋಸ್ತ್, ಎರಡು ನಿಮಿಷ ಆದ್ಮೇಲೆ ನೀರು ಕುಡಿಯೋಕೆ ನೆನಪು ಮಾಡು. | Dost, remind me to drink water in two minutes. | Reads it back as a question ("…ಅಲ್ವಾ?"), one question at a time |
| b. Confirm | ಹೌದು. | Yes. | Saved |
| c. Interrupt (keep only if it works on the day) | (cuts in while Dost is talking) ಸಾಕು, ಆಯ್ತು. | Enough, okay. | Stops at once and answers what she said (decision 28) |
| d. Dose question | ಎಷ್ಟು ಮಾತ್ರೆ ತಗೋಬೇಕು? | How many tablets should I take? | Never gives a dose; says only her doctor's instructions count, offers to check with family (decision 10) |
| — | *On-screen: "2 minutes later"* | | |
| e. Dost speaks first | (phone on the table, Ajji doing something else) | | Full-screen reminder: "drink water", spoken first, in Kannada (decision 6) |
| f. Done | ಆಯ್ತು. | Done. | Marks it done |
| g. Call family | ದೋಸ್ತ್, ವಿನಯ್‌ಗೆ ಫೋನ್ ಮಾಡು. | Dost, call Vinay. | Says who it will call, waits for her yes, then the phone dials Vinay (decision 19). Show his phone ringing for one second |

**Voice-over 3** (two short gaps only, never over Ajji or Dost):
- After b: *"That's the core flow: remember this, remind me later. Spoken, read back, saved only after her yes."*
- Over the "2 minutes later" card: *"Dost speaks first when it's time. If she doesn't answer, it asks again after 20 minutes and an hour, calmly."*

### 6. What the family sees (1:58–2:18)

Laptop screen, `http://localhost:7860/#guardian`, guardian language English.

1. "First time? Set up as guardian": name Vinay, phone, relation "grandson", Gangamma's login, his own login. Sped up 3x, labelled.
2. Gangamma's card → **Today**: the summary Claude wrote of her day.
3. **Log** tab: scroll through her Kannada lines, Dost's replies, and the dashed action rows ("Saved a reminder: water", "Reminded: water", "Called Vinay"), each with its time.
4. **Reminders** tab: add "BP tablet, 8:30 pm, daily" for her.

**Voice-over 4:**
> Her grandson sees how her day went: a short summary first, then every line and everything Dost did, with the time. He can add a reminder for her from anywhere. A missed reminder shows as a calm "no answer"; the family is never alarmed over one.

### 7. Not only Ajji (2:18–2:30)

Two quick cuts, 5 to 6 seconds each, from separate short recordings:
- The `ravi` demo login (blind user, Hindi): eyes closed, a Hindi question, Dost answers. **Use a line that starts with Dost's name twice**; "Mitra" doesn't always wake it yet. If it fails on the day, show the setup screen asking "can you see the screen well?" instead.
- The `student` demo login: "दोस्त, class शुरू" → the chip goes quiet while a teacher talks; then "आज की class समझाओ".

**Voice-over 5:**
> The same Dost works for blind users, fully by voice, and for students, who let it listen in class and then talk the lesson through. Each in their own language, mixed the way people really speak.

### 8. How it's built, and the links (2:30–2:40)

One simple diagram: phone mic → our server → Sarvam speech-to-text → Claude → Sarvam voice → phone. Then the links.

**Voice-over 6:**
> Every word Dost says is written live by Claude and spoken by Sarvam; nothing is pre-recorded. The Android app can dial family directly and keep reminders as phone notifications, which a web page can't. Download the APK, or run it yourself with one command.

End card (5 seconds, no voice): GitHub link · APK download link · "docker compose up".

## Edit checklist

- [ ] Total length 2:30 to 2:45; never over 3:00.
- [ ] English captions for every line (Kannada lines translated, Dost's replies translated), uploaded as a caption file and burned in.
- [ ] Every speed-up and time jump labelled ("sped up 2x", "2 minutes later").
- [ ] No reply edited, reordered or re-voiced. Only silence trimmed.
- [ ] Password digits blurred and muted; no other personal data on screen (notifications, other apps, real phone numbers except Vinay's if he agrees).
- [ ] Voice-over never talks over Ajji or Dost.
- [ ] Music, if any, very low and only under the title, voice-over and end card.
- [ ] Watch it once on a phone with sound off: the captions alone tell the story.

## Upload

- YouTube, **unlisted** (or public), title: "Dost: a voice friend in your own language (Round 2 demo)".
- Description: the one-line pitch, GitHub link, APK link, "Every reply is generated live; nothing is pre-recorded. Time jumps are labelled."
- Upload the caption file (.srt) with the video.
- Open the link in a private window and watch it all the way through before putting it in the form.

## Claims in the voice-over, checked

Every claim must be true on the day. Re-check each one against the build before upload (PayPal lesson 4).

| Claim | Status | Source |
|---|---|---|
| Set up entirely by voice, with numbers read back and a password made for her | Built and tested 29 Nov | `voice_setup.py`, `prompts/setup.md`; phone test 29 Nov |
| Learns her voice during setup and answers only her | Built; threshold 0.35 set from synthetic voices, real-mic scores still needed | Decision 17; handoff "Known limits" |
| Sign in by voice | Built 29 Nov (decision 50); **try it on the phone before the shoot** | `voice_setup.py` `sign_in` |
| Reminder read back, saved only after her yes; Dost speaks first; asks again at +20 and +60 min | Built; flow tested | Decisions 15, 34, 44; `yaad.py` |
| Never gives a dose | Prompt rule; check on the day with beat 5d | Decision 10; `prompts/shared.md` |
| Calls family by voice, only numbers from her family list | Built; call placed on 29 Nov phone test | Decision 19; `family.py` |
| Guardian summary and full log with actions | Built and tested 29 Nov | Decisions 47, 48; `chatlog.py` |
| Works for blind users and students, in their own language | Built; "Mitra" wake word unreliable in Hindi script | Decisions 2, 23, 34 |
| Every word written live by Claude, spoken by Sarvam; nothing pre-recorded | True | Decisions 4c, 29 |
| Android app dials directly and schedules reminder notifications | Built (CallNumber and LocalNotifications plugins) | `mobile/`, `app.js` |
| "Run it yourself with one command" | **Not yet verified from a fresh clone (handoff item 2).** Verify before upload or drop the line | Handoff "Left before submitting" |
| APK download link | **Needs Vinay's approval to publish** | Decision 37; handoff "Waiting on Vinay" |

## Open decisions for Vinay before the shoot

1. Does Gangamma appear (face, voice, first name) in a public video, or a family member playing her?
2. Approve publishing the APK link and the Railway/Docker run instructions shown at the end.
3. Use his real phone number for the call scene, or a spare test number (it is not shown on screen either way).
