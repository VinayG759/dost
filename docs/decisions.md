# Dost: decisions log

Every decision Vinay has made about Dost, in one place. **Every deliverable (submission, prompt, pitch, code) is checked against this list, line by line, before it is called done.** Add a line here the moment a new decision is made.

## Product
1. **Platform: an Android mobile app**, installed on the user's phone. Not a website or PWA. **Round 2 exception** (27 Nov, Vinay): the prototype is a web page the phone's browser opens, served by our Docker server, because judges start it with docker-compose. Android stays the real product. The submission must give **proper instructions on how Dost works**: that the real product is the Android app, what the prototype shows, and how a judge uses it step by step.
2. **Language depends on the user** (updated 29 Nov, Vinay). **Ajji (Gangamma), our real user: Kannada only**, everyday Bengaluru spoken Kannada in the family register (4a, 4b). **Students and blind users choose their language at account setup** (no automatic detection). They get everyday mixed speech the way people really talk (Hinglish, Kannada with English words, and so on): not tuned word by word like Ajji's, but not formal or bookish either.
3. **Users: older people and blind or low-vision people.** Every feature works with eyes closed.
4. **Natural friend voice and personality**: warm, informal, filler words, like a real friend. This is the key part.
4a. **Spoken local slang, never standard/written language** (26 Nov): Dost says "agthilla", not "aaguvudilla", because that's what older people understand. **Target: natural everyday Bengaluru spoken Kannada**, not a copy of Gangamma's own regional dialect; she has lived in Bengaluru for 26 years and understands it. The AI's words follow `spoken-kannada-guide.md`, which Vinay corrects. **Word-level care is for Ajji only** (27 Nov, Vinay): the guide, never-say list and auto-fix table are built for her Kannada. For students and blind users, Dost speaks natural, friendly everyday language, with no word-by-word tuning.
5. **Not always listening in the background.** The user switches Dost on; while on, it wakes when spoken to by the name the user chose for it.
6. **Dost speaks first**: medicine reminders, "yaad rakhna" reminders, the quiet-day check-in.
7. **Only what is in our control.** No claims about things Android or the hardware won't allow.

4b. **Talk like family, not like a stranger** (26 Nov, corrected by Vinay): Dost uses the informal family register Vinay uses with Gangamma: **"nin"** (not "neevu"), **"nodu"** (not "nodi"), "torsu", "tago", **"helu"** (never the clipped "hel", which sounds rude), with clipped spoken endings like **"ond"**, **"aar"**, **"aathyalla"**. Some clipped commands sound rude (e.g. "hel") and others are fine (e.g. "tago"); there is no general rule, so Dost follows the never-say list in `spoken-kannada-guide.md`, which Vinay extends. The respectful "neevu / nodi / heli" forms are what strangers use. Still never the commands elders use with younger people, such as "-oge" ("maadoge", "hogoge").
4e. **Dost is part of the family, not a stranger** (26 Nov): it calls her **"Ajji"**, as Vinay does.

4c. **Every line Dost speaks is generated live by the model; nothing is a fixed, hardcoded sentence** (changed by Vinay 27 Nov; replaces the earlier plan of pre-written, pre-recorded lines). The model follows the style in `spoken-kannada-guide.md` (read at startup, never copied into code); an instant word-swap table and never-say list (also read from the guide) run before speaking; a weekly review of live replies feeds corrections back into the guide. `dost-scripts.md` is a style reference of how Dost should sound, not lines to read out.

4d. **Dost talks the way Vinay talks to Gangamma** (26 Nov): his words, slang, rhythm and pauses, taken from his role-play recordings, become the model for Dost's scripts. **No voice cloning:** Dost does not use Vinay's voice.

## Health
8. **The doctor briefs Dost directly**; Dost reads it back for the doctor to confirm.
9. **The son confirms every doctor visit**: Dost sends him photos of the prescription and medicines, plus a summary. Medicines on the written prescription start reminders straight away, marked unconfirmed. Risky changes (stopping a medicine, a doubled dose, anything not on the prescription) wait for his yes.
10. **Never doses or diagnoses.** Dost repeats only the doctor's instructions. General friend-style food tips ("sihi kammi maadi") are fine, but are never presented as the doctor's words unless the doctor said them.
11. **Medicines are named by how they look** (size, colour, shape) and by her own names ("sugar maatre"), never chemical names.
12. **"Idu sarina?"**: she shows a tablet before taking it, and Dost confirms or corrects. If tablets look alike, it asks for the strip.
13. **Reports are read through the camera and compared with earlier ones.**

## Core features (from the core / next / later list in dost-idea.md)
14. Health memory (doctor, reports, medicines, diet)
15. **"Yaad rakhna" reminders**: "remember this, remind me later"
16. Quiet-day check-in, and telling the family if there's no reply
17. **Dost knows its owner's voice and answers only its owner** (updated 29 Nov, Vinay: for all three users). Anyone else (family, TV, a teacher) is a background voice and gets no reply. In class mode, the teacher's voice is listened to and saved, and the student's voice is answered; Dost must not mix them up. The quiet-day check counts only the owner.
18. Read anything through the camera, with "thoda left" guidance: find the page shape first, then take the photo automatically
19. Call family by relation ("maganige phone maadu")
20. Daily family update

## Next / later (not in submissions unless asked)
21. SOS and fall check, the bystander emergency flow, scam shield, medicine running out, "where am I", the no-reply decision tree and lost-phone alerts, calling Dost from any phone.
22. Hand off to specialists (Be My Eyes, Lookout) instead of competing with them.
23. **Students are a user group in the Round 2 story** (27 Nov, Vinay; earlier only "where Dost grows next"): a student switches Dost on in class; afterwards they have an **interactive spoken session** with Dost to understand what was taught that day (asking, being asked, going over what they missed), not just notes. **In any language** the student speaks, mixed the way they talk (decision 2), not only Kannada.

## Business
24. **Whoever cares for the user pays**: children for parents, the user if they work, parents for a blind child, the home for old-age home residents.

## Voice engine
26. **A small server sits between the phone and the AI services** (26 Nov, Vinay chose option B). The phone streams Ajji's voice to our server; only the server holds the Sarvam and Claude keys, calls them, and runs the word-swap table and never-say list (4c) before Dost speaks. Keys never go inside the app. Built and tested on the laptop first.
27. **Everything is live and streamed** (26 Nov): her speech becomes text *while* she speaks, goes to Claude the moment she finishes, and Claude's reply becomes voice sentence by sentence as it is written. Target: under 0.8 s from her last word to Dost's first sound (see `research-latency-interruptions.md`).
28. **Interruptions are handled properly and Dost never gets confused** (26 Nov): when she talks over Dost, it stops at once, drops the rest of its reply, remembers only what she actually heard, and answers what she just said. "Haa", "hmm", "houdu", the TV and other people don't count as interruptions. A medicine instruction cut off halfway is repeated in full.
29. **Voice: Sarvam bulbul v4-flash, "chaitra_kn_conversation", pace 1.0, default modulation, for all three users** (all three added 29 Nov, Vinay) (Vinay picked it by ear, 27 Nov: "the voice is perfect"). Ajji's listening test can still change it. **Open problem:** it doesn't deliver sentence endings properly: questions (?), statements (.) and exclamations (!) don't sound like they end that way.
30. **Nothing about Dost is hardcoded in the code** (27 Nov): words and style come from the docs, the person (her name, family, language) from a profile file, and technical settings (model, voice, timings) from a settings file. Code only reads them.

## Round 2 (India Runs on Voice)
31. **Round 2 extends Dost under the theme "Everyday access for all"** (27 Nov, Vinay; changed from Healthcare the same day because Dost is a friend for several groups, not a health app). The deck and video show the whole Dost: every core feature (14–20) and every user group, with health as one of the things a friend helps with. The build is one core flow done well, because the brief asks for "one core flow that works end to end".
32. **Vinay builds the Round 2 prototype alone** (27 Nov). No teammates on the build, so no parallel worker plan.
33. **Learn from past failures before building** (27 Nov, Vinay): the lessons from Fastforward's comparison with the PayPal gallery (`lessons-from-paypal.md`) are checked against every Round 2 deliverable, the same way as this log.
34. **Round 2 build: "yaad rakhna" (remember this, remind me later) is the one core flow** (27 Nov, Vinay). Build order: **Ajji first** (Kannada), **then blind users** (multilingual), **the student session last**, only if time allows (built 28 Nov as class mode: `?user=student`).
35. **Completely hands-free, voice only, for all three user groups** (27 Nov, Vinay): no buttons to use Dost; everything is done by speaking. The screen still matters (it explains how Dost works for judges and family), but nobody needs to touch it. Fits decision 5: while Dost is on, it wakes when called by its name. **Switching on** (27 Nov, Vinay): an **account setup at the very beginning** where the user (or family) grants every permission once (microphone, sound, notifications). After that, opening Dost means it is on, and it wakes on its name; nothing needs touching.
36. **Camera, media and Wispr Flow are postponed to the finale** (29 Nov, Vinay). Not in Round 2: the in-app camera, storing Ajji's reports and the tablets she shows, and showing the guardian how Dost identified each tablet (photo with the tablet marked).
37. **Round 2 also ships an Android app with a download link** (29 Nov, Vinay, Sara's scope): a one-time account setup at first launch (language, family contacts, permissions, the owner's voice), a ready-made account for Ajji with login details, calling family by voice, and one guardian dashboard covering all three users. The demo video shows the app, says what a web app can't do, and gives the download link. The docker-compose web version stays for the judges' required run.
38. **Depth over breadth: Ajji and blind users first, built completely with no loose ends** (29 Nov, Vinay). The student keeps today's class mode and nothing more for now.
39. **No UI is built before Vinay approves its design** (29 Nov, Vinay). **Approved 29 Nov** ("everything in UI looks good"; Sara may improve details): https://claude.ai/artifact/UaG7ixLt4perVYjC5aKUtL. The guardian can add reminders.
40. **Setup order when anyone opens Dost** (29 Nov, Vinay; updated after his phone test): (a) the app opens straight into Dost greeting them and asking, by voice, which language they prefer; (b) in that language, Dost asks about the user (who it's for); (c) a blind or low-vision user does the whole setup by voice; an older person or a student is asked whether to carry on by voice or on the screen, and either works. Wording about sight is respectful (never blunt words like "ಕುರುಡ"), and Dost never reacts to it as good or sad. Setup speech is everyday, never bookish; the setup conversation uses Sonnet for this. Users can give Dost any name (decision 5).
41. **Colour palette** (29 Nov, Vinay's second image; the red palette was rejected): darkest teal #003135, dark teal #024950, rust #964734, teal #0FA4AF, light aqua #AFDDE5. Sara's use: dark teal is Dost's main colour; rust only means "needs attention" (missed reminder, end call); bright teal only for large shapes (too faint for small text on white); backgrounds a very pale aqua (#EEF6F7) with white cards; blind screens are white and light aqua on darkest teal.
42. **Hosting: Railway and Vercel** (29 Nov, Vinay). The keys go on the hosted server and stay there until at least 2 Dec. Sara may install the Android build tools on the laptop (about 3–5 GB).
43. **The voice link is a WebSocket, not WebRTC** (29 Nov, Vinay, option A). Railway accepts only HTTP/TCP traffic coming in, and WebRTC needs UDP. One transport everywhere (Railway, Docker, the web page, the Android app); WebRTC is removed, not kept alongside. Echo is handled by the browser's echo cancellation and, on Android, the call-mode microphone.
44. **A missed reminder is handled calmly, not cautiously** (29 Nov, Vinay: "she could be doing some work and kept her phone somewhere; Gangamma can still take care of herself"). Dost reminds once at the time, asks again after 20 minutes and again after 1 hour. One missed reminder never alerts the family; the guardian dashboard shows it as a neutral "no answer". The family is alerted only when she hasn't spoken to Dost all day (the quiet-day check, decision 16).
45. **Owner-voice trade-offs** (29 Nov, Vinay took Sara's recommendations): (a) a stranger's bare "Dost" (too short to match) still wakes Dost and gets a greeting, but what they say next is dropped, so the owner never has to say a sentence to wake it; (b) interruptions stay fast (decision 28), so the TV or a stranger can still cut Dost off mid-reply, said openly as a known limit; (c) the student profile is Hindi too; (d) a cough that cuts Dost off leaves Dost silent rather than asking to repeat.

## Repo
25. GitHub repo `VinayG759/dost` is public, with real family details. Vinay's choice (13 Nov).
