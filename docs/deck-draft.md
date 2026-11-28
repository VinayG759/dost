# Dost: Round 2 deck (DRAFT for Vinay's review)

Marks on every claim: **[V]** verified, with the source listed at the end · **[C]** a company's own claim · **[R]** our reasoning. Remove the marks before the PDF is made, but keep the sources slide.

Items marked **VINAY TO DECIDE** are his calls and are not filled in.

---

## 1. Dost: a voice friend that families pay for

**Dost is a voice friend on the phone for older people, blind or low-vision people, and students. You call it by its name and talk in your own language; nobody touches the screen.**

- **Who pays:** whoever cares for the user. Children pay for their parents, parents for a blind child, and students for themselves. [R, decision 24]
- **Price:** VINAY TO DECIDE. For reference, Indian elder-care subscriptions have charged about ₹800–1,000 a month per family [C: IVH Senior Care, Alserv, both older reports]. Our running cost is set out on slide 6.
- **First paying customer:** VINAY TO DECIDE (for example, families in one Bengaluru apartment complex or one old-age home).

## 2. The problem

- Most of what a phone does assumes you can read, type and tap. An older person who doesn't read the app's language, or a blind person, can't set a reminder, check what's coming up or keep track of a medicine on their own. [R]
- Voice assistants exist, but they speak formal, written-style language and take commands. Older people understand the everyday spoken language their family uses. Ajji understands "agthilla", not the written "aaguvudilla". [R, from our own user; decision 4a]
- So a family member does it for them, by phone, every day, or it doesn't get done. [R]

## 3. Who it's for, and how many

- **Older people:** 149 million Indians aged 60+ in 2022 (10.5% of the population), projected to reach about 347 million by 2050. [V: UNFPA India Ageing Report 2023]
- **Blind and low-vision people:** about 4.8 million blind and 29.2 million with moderate or severe visual impairment in 2017. [V: study citing the National Blindness and Visual Impairment Survey 2015–19]
- **Students:** 4.33 crore (43.3 million) enrolled in higher education in 2021–22. [V: AISHE 2021–22, Ministry of Education]
- **Our real user:** Ajji (Gangamma), Vinay's grandmother, who has lived in Bengaluru for 26 years and speaks Kannada. Every line Dost says to her follows a style guide written by her family. [V: our own user]

## 4. What we built (Round 2 prototype, working)

One flow, end to end: **"yaad rakhna"** (remember this, remind me later).

1. She says "Dost" and Dost wakes. The TV and other voices are ignored until then.
2. She says what to remember, in her own words: "naale belige sugar maatre nenpu maadu" ("remind me about my sugar tablet tomorrow morning").
3. Dost reads it back and asks one question at a time. It saves only after her "haa" (yes).
4. At the time, **Dost speaks first**: "Ajji, it's time for your sugar tablet. Did you take it?" She answers by voice: done, or later.

- **The same build for three users:** Ajji in everyday Bengaluru Kannada; a blind user in any language, with the language detected automatically; a student with class mode (Dost listens in class, then talks them through it).
- **Every reply is generated live; nothing is pre-written.** Ajji's replies pass through a family-written never-say list before Dost speaks, for example "neevu → nin": family, not stranger.
- **One command to run** (`docker compose up`), with no buttons anywhere.

## 5. What is different

- **Medicine-reminder apps are crowded:** MediVoice, Med AI, Silver Saathi, SAHAI, Medikle and others. [C: their sites] They list languages. Dost speaks the *spoken, family* form of the language, and Ajji can cut in mid-sentence. [R]
- **Camera reading for blind users** is led by Google's Guided Vision in Gemini Live (launched 1 Oct 2026). [V: Unite.AI report] Dost hands that off rather than competing with it.
- **Talking through study material:** NotebookLM's interactive mode is **English only**. [V: Google NotebookLM help page; re-check before submitting] Dost talks a student through *their own class that day*, in the language they speak.
- **No single app** we found serves older people, blind users and students together, each in their own spoken language. [R: our search on 27 Nov; not a claim that nobody does it]

## 6. What it depends on, and what if it gets costly or stops

| Service | What it does | Price | If it gets costly or stops |
|---|---|---|---|
| Sarvam speech-to-text (saaras v4) | Hears speech, detects the language | ₹0.49 per minute [V: Sarvam pricing page] | Another Indian-language STT (AI4Bharat IndicConformer is open source) [R] |
| Sarvam voice (bulbul) | Speaks | ₹3 per 1,000 characters [V: Sarvam pricing page; one guide says ₹2] | Other Indic voices exist; the voice is a single line in a settings file [R] |
| Claude Haiku 5.5 (Anthropic) | Writes every reply | $0.10 in / $0.50 out per million tokens [V: Anthropic] | The model is a single line in a settings file; the prompts are plain files [R] |

- **Running cost:** about **₹1.3 per minute of conversation**. [R: our arithmetic from the prices above]
- **The cost that matters:** in this prototype, Dost sends room audio to speech-to-text the whole time it's on, so it can hear its name. That's about ₹29 per hour, even in silence. [R] **On Android, a wake-word engine on the phone listens for "Dost" for free, and only speech after the name is sent.** That is what keeps a monthly plan profitable. [R]
- **Class mode** costs about ₹30 per hour of class in speech-to-text. [R]
- **Keys stay on our server.** The phone never holds them, so switching providers needs no app update. [V: our build, decision 26]

## 7. Launch plan

- **First users:** Ajji and the families around us in Bengaluru, Kannada first, because we have a family-written style guide only for Kannada. [R]
- **Next:** blind users through organisations that work with them, and students through colleges. Both already work in any language in the prototype. [R]
- **Growth:** every language gets the same family-written style guide that Kannada has: a never-say list and the auto-fix table, written by real families and corrected weekly from real conversations. [R, decision 4c]
- **Android app:** the real product. The phone does wake-on-name and alarms; the same server does the rest. [R]
- VINAY TO DECIDE: dates and numbers for the first 100 users.

## 8. Honest limits

- Reminders are spoken only while the web page is open. On Android they will use the phone's alarms. [R]
- Delay is about 1.8 seconds from her last word to Dost's voice; our target is 0.8 seconds. [V: measured on our laptop, 26 Nov]
- Dost never gives a dose and never diagnoses. It repeats only what the doctor said. [V: our prompt, decision 10]

## Sources

- UNFPA India Ageing Report 2023 (via UNFPA India / The Hindu): https://india.unfpa.org/en/news/india-ageing-elderly-make-20-population-2050-unfpa-report
- Visual impairment, India: https://pmc.ncbi.nlm.nih.gov/articles/PMC9789807/ and NPCB&VI: https://npcbvi.mohfw.gov.in/writeReadData/mainlinkFile/File341.pdf
- AISHE 2021–22 (PIB): https://pib.gov.in/PressReleasePage.aspx?PRID=1999713
- Sarvam API pricing: https://www.sarvam.ai/api-pricing
- NotebookLM interactive mode: https://support.google.com/notebooklm/answer/16212820
- Google Guided Vision: https://www.unite.ai/google-brings-real-time-visual-assistance-to-blind-users-on-android/
- Elder-care subscription prices (older reports): https://yourstory.com/socialstory/2021/05/alserv-chennai-based-eldercare-startup-covid-fight/amp and https://yourstory.com/2018/12/noida-based-ivh-senior-care-lending-helping-hand-elderly-offers-healthcare-doorstep
