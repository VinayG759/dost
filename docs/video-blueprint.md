# Dost Round 2 video: final brief and script

For the video editor session. Vinay's plan of 30 Nov evening (decision 69). **Hard limit 3:00; aim for about 2:50.** Vinay is low on allowance: work efficiently, and don't redo finished work.

## Inputs (all in C:\Users\vinay\Desktop\Dost)

| File | What |
|---|---|
| `ajji video.mp4` | The real clip: Gangamma using the Dost app on Vinay's phone. 74.0 s, 478×850 (portrait) |
| `WhatsApp Image 2026-11-30 at 7.42.11 PM.jpeg` | Gangamma's photo |
| `private/server-30nov.log` | The server log of that conversation. Use it for the exact words she and Dost said (look for `'role': 'user', 'content'` lines and `Generating TTS [...]` lines around 19:30–19:45 IST) so the captions are her real words and Dost's real words, translated |

Voice-over: **Vinay's voice clone** (you already have it), labelled once on screen: "Voice-over: AI voice (Vinay's)." Dost's voice in the clip is real (Sarvam "Chaitra").

## Edits to the clip

1. **Play it completely.** Don't change, reorder or speed up anything Gangamma or Dost says.
2. **Cut the 5–7 second pause** after she asks Dost to call her son (before Dost replies). Put a small label at the cut: "pause trimmed".
3. **Remove Vinay's whispering** in the background (he was prompting her). Use noise reduction or voice isolation on the gaps between her lines; where the whisper overlaps her speech, reduce it only as far as her voice stays clear. Never make her or Dost sound distorted. If a whisper can't be removed cleanly, leave it quiet rather than damage her line.
4. **Captions** under every line, from the log: her Kannada with the English translation, and Dost's Kannada with the English translation.
5. Show the portrait clip centred on a plum (#5E2D5E) background. Put the captions beside or below it, readable at 1080p.
6. On screen during the clip, small: "Real user, real conversation. Only a pause trimmed."

## Script and timeline

### 1. Intro (0:00–0:20): voice-over over a title card, then her photo

> Hi, I'm Vinay. This is Dost: a voice friend on the phone for older people, blind people and students, in their own language. Nobody has to type or tap; they just talk. Their family pays for it.
> Now, a live demo with a real user: my grandmother, using the Dost app.

Picture: title card "Dost: a voice friend in your own language" on plum. Then her photo with "My grandmother, Gangamma · Bengaluru" from "my grandmother" onward.

### 2. The clip (0:20–about 1:30)

The clip, edited as above (74 s minus the trimmed pause). No voice-over over it.

### 3. What you just saw (about 1:30–2:00): voice-over

Check every sentence against the log before recording; change any detail that doesn't match what really happened.

> Here's what you just saw. She woke Dost by calling it Manasa, the name she chose for it. She asked it to remind her to take her tablets at eight at night: one tablet before dinner and two after. Dost saved that reminder in her own words, and never changes a dose. Then she asked it to call her son. Dost checked who she meant and dialled him straight away.

Picture: short replays from the clip (her asking, the reminder on the home screen, the call screen). No new footage.

### 4. Not just a demo (about 2:00–2:20): voice-over

> This isn't a one-off demo. We've been testing Dost with my grandmother for the past two days, and it works as intended. Some polishing is left, like how it handles interruptions.

Picture: her home screen with the next reminder, or her photo.

### 5. Blind people and students (about 2:20–2:38): voice-over

> For blind and low-vision people, everything is by voice: they even set up their account by talking, and Dost answers only its owner's voice. For students, Dost listens quietly in class, then talks the lesson through in their own language.

Picture: two simple cards in the app's style (plum and sand): "Blind & low vision: everything by voice" and "Students: listens in class, then explains".

### 6. Where it stands, and close (about 2:38–2:50): voice-over

> The complete codebase is built and open source; what's left is testing, and Dost is still under development. What makes it different: it talks the way her family talks, and listens the way she talks.

End card (5 s, no voice): **Dost** · github.com/VinayG759/dost · Everyday access for all

## Rules

- **3:00 hard limit.** If it runs over, shorten section 3 first, then section 4. Never cut the clip itself except for the pause.
- **Every claim must be true.**
  - Check section 3 against the log.
  - Say "two days of testing" only as Vinay wrote it.
  - Don't claim Dost wakes from a locked phone (it needs the app open; decision 70).
  - Don't mention reports or the camera (decision 36).
- **Nothing private on screen:** no passwords, no phone numbers (blur her son's number if the call screen shows it), no notifications.
- **Colours and style:** plum #5E2D5E, dark plum #2A1529, sand #C99340, background #F7F2EE. Flat, no sparkles or gradients.
- **Export:** 1080p MP4 plus an .srt caption file, to `C:\Users\vinay\Desktop\my discussions\`.
- **Don't upload anywhere.** Vinay uploads.

## YouTube text (for Vinay to paste)

**Title:** Dost: a voice friend that talks like family (India Runs on Voice, Round 2)

**Description:**
Dost is a voice friend on the phone for older people, blind people and students in India. They just talk to it, in their own language, and their family pays for it. In this video, Vinay's grandmother Gangamma uses Dost (she calls it "Manasa") to set a tablet reminder and call her son, by voice only. Real user and real conversation; only a pause was trimmed. The voice-over is an AI voice. Code: https://github.com/VinayG759/dost · Theme: Everyday access for all.
