# Dost Round 2 deck: every claim, its mark and its source

Marks: **V** verified (source checked 30 Nov 2026 unless stated) · **C** a company's own claim · **R** our reasoning or our own arithmetic · **B** our own build or test (repo or test log).

Deck: `docs/deck/dost-deck.pptx` and `docs/deck/dost-deck.pdf` (10 slides).

| Slide | Claim | Mark | Source |
|---|---|---|---|
| 1 | Dost is a voice friend for older, blind or low-vision people and students; you call it by name; nobody touches the screen | B | Decisions 3, 5, 23, 35; README |
| 1 | Whoever cares for the user pays: children, parents of a blind child, an old-age home, the user if they earn | R | Decision 24 (our business model, no paying customer yet) |
| 1, 2 | Price per month; first paying customer | — | **[Vinay to fill]** |
| 2 | Near Ones charges ₹499 a month for AI check-in calls with medicine reminders | C | https://nearones-live.pages.dev/ (Basic plan; no independent source found) |
| 2, 6 | 149 million Indians aged 60+ in 2022 (10.5%), about 347 million by 2050 | V | UNFPA & IIPS, India Ageing Report 2023 (26 Sep 2023): https://india.unfpa.org/en/news/india-ageing-elderly-make-20-population-2050-unfpa-report |
| 2 | Running cost about ₹1.3 per minute of talking; about ₹390 a month at 10 minutes a day | R | Our arithmetic from Sarvam and Anthropic list prices (28 Nov; prices re-checked 30 Nov, see slide 9 rows). 1.3 × 10 × 30 = 390 |
| 2 | Dost is the daily help a son or daughter can't give from another city | R | Our reasoning |
| 3 | Phones assume reading, typing, tapping; an older person who can't read the app's language, or a blind person, can't set a reminder alone | R | Our reasoning, from one family, said so on the slide |
| 3 | Voice assistants speak the written, formal language | R | Our observation; not a tested comparison of named assistants |
| 3 | Gangamma, Vinay's grandmother, 26 years in Bengaluru, understands "agthilla", "nin", "nodu", not "aaguvudilla", "neevu", "nodi" | B | Decisions 4a, 4b; `docs/spoken-kannada-guide.md` |
| 4 | Gangamma's Dost is called Manasa and wakes on that name; speech before the name is ignored | B | Decision 68; `server/wake.py` |
| 4 | Reads back, one question at a time, saves only after "haa" | B | Decision 34; test plan B3 |
| 4 | Speaks first; no answer → asks again after 20 min and 1 h → family sees "no answer" | B | Decision 44; test plan F |
| 4 | Real product is an Android app; judges run the web version with `docker compose up` | B | Decisions 1, 37; README |
| 4 | Never gives a dose, never diagnoses | B | Decision 10; `server/prompts/shared.md` |
| 5 | Spoken Bengaluru Kannada from a style guide, never-say list and word-fix table built from Vinay's conversations with his grandmother | B | Decisions 4a–4d; `docs/spoken-kannada-guide.md`, `server/register.py`. Vinay confirms the wording "real conversations" |
| 5 | Every reply written live by Claude, checked against the list before Dost speaks; nothing pre-recorded | B | Decision 4c |
| 5 | Waits 1.1 s of quiet before deciding she has finished | B | Decision 52; `server/settings.toml` `turns.pause_secs` |
| 5 | "Haa"/"hmm" don't stop it; real talking over it stops it at once | B | Decision 28; `turns.speech_start_secs = 0.35` |
| 5 | Answers only its owner, voiceprint from about 15 s of speech | B | Decision 17; `server/voiceprint.py` |
| 5 | Speech-to-text and voice are Sarvam's, replies are Claude's | B | `server/settings.toml` |
| 6 | 4.8 million blind and 29.2 million with moderate or severe visual impairment (2017 estimate) | V | Indian J Ophthalmol 2022, citing the National Blindness and Visual Impairment Survey 2015–19: https://pmc.ncbi.nlm.nih.gov/articles/PMC9789807/ . Other estimates differ (IAPB: 9.2 M blind); this one is the survey-based one |
| 6 | 4.33 crore students in higher education, 2021–22 | V | Ministry of Education, AISHE 2021–22 (PIB, 25 Jan 2024): https://pib.gov.in/PressReleasePage.aspx?PRID=1999713 |
| 6 | Calling family by relation; daily summary for the guardian | B | Decisions 19, 48; test plan E, K |
| 6 | Blind users set up the whole account by voice; language chosen at setup | B | Decisions 2, 40; phone-tested 29 Nov |
| 6 | Class mode listens in class, then talks it through in their language | B | Decision 23; test plan G |
| 7 | Built and tested: reminders, owner voice, voice setup, calling family, guardian summary and log, class mode | B | Handoff test plan; brief from Dost 3 (30 Nov) |
| 7 | In progress: two reports compared; tablet named against the doctor's list, asks for the strip if two look alike | B | Decision 36. **Change to "in the Round 2 build" only after Dost 3 confirms they work** |
| 7 | 2 to 3.5 s to the first word (phone test 29 Nov; measured 1.75–3.6 s, median about 3.1 s); target under 1 s | B | `private/phone-test.log`, server LATENCY log; `docs/video-blueprint.md` |
| 7 | Owner-voice scores on synthetic voices only: same 0.42–0.81, others ≤0.24 | B | `test_voiceprint.py`; README. No real-mic numbers yet |
| 7 | Web prototype speaks reminders only while open; Android uses phone alarms | B / R | README (web: built); Android alarms: our plan |
| 8 | Saathi AI: voice companion for Indians 60+, Hindi and English | C | https://www.producthunt.com/products/saathi-ai |
| 8 | Near Ones: AI check-in calls with medicine reminders, ₹499/month | C | https://nearones-live.pages.dev/ |
| 8 | Voice medicine-reminder apps MediVoice, SAHAI, Medikle read reminders in several languages | C | Our competitor search of 27 Nov (`docs/deck-draft.md` earlier version). **Not re-checked today.** "Silver Saathi" and "Med AI" from that list were dropped: a search today found no such product |
| 8 | Gemini Live Guided Vision describes the camera view for blind users, launched 1 Oct 2026 | V | https://blog.google/innovation-and-ai/products/gemini-app/guided-vision-gemini-live/ |
| 8 | NotebookLM interactive mode is English only | V | https://support.google.com/notebooklm/answer/16212820 |
| 8 | Who Dost serves that each doesn't | R | Our reasoning from their own descriptions |
| 8 | "The one thing only Dost shows" | R | Our claim about our demo, not "nobody has done this" |
| 9 | Sarvam speech-to-text ₹0.49 a minute (real-time, streaming, batch, pay as you go) | V | https://docs.sarvam.ai/api-reference-docs/getting-started/pricing |
| 9 | Sarvam Bulbul v4 Flash ₹2 per 1,000 characters | V | Same page (pay as you go; ex GST) |
| 9 | Claude Haiku 5.5: $0.10 in, $0.50 out per million tokens | V | Anthropic API pricing (prompts up to 100K tokens) |
| 9 | Sarvam 105B: ₹10 in, ₹25 out per million tokens | V | Sarvam pricing page ("introductory pricing through the end of 2026") |
| 9 | AI4Bharat IndicConformer: open source (MIT), 22 Indian languages incl. Kannada | V | https://github.com/AI4Bharat/IndicConformerASR ; https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual |
| 9 | AI4Bharat Indic Parler-TTS: open source, Kannada voices | V | https://huggingface.co/ai4bharat/indic-parler-tts (Apache 2.0 on Hugging Face; one catalogue says MIT) |
| 9 | LiveKit Agents: open source, Apache 2.0 | V | https://github.com/livekit/agents (its turn-detection models have a separate licence) |
| 9 | Pipecat and WeSpeaker are open source and free; WeSpeaker runs on our server | B | `server/requirements.txt` (pipecat-ai 1.17.0), `server/voiceprint.py` |
| 9 | Every provider and model is one line in `server/settings.toml`; keys only on our server, so no app update | B | `server/settings.toml`; decision 26 |
| 9 | Streaming room audio costs about ₹29 an hour even in silence | R | ₹0.49 × 60 = ₹29.4 |
| 9 | openWakeWord: open-source on-device wake-word engine | V | https://github.com/dscripka/openWakeWord (Apache 2.0). Not tested with "Manasa" or Kannada yet. Picovoice Porcupine left out: its free tier reportedly ended 30 Jun 2026 |
| 10 | Gangamma is the first user; reviews of her conversations correct the style guide | B | Decisions 4a, 4c, 66 |
| 10 | Families → old-age homes → parents of blind children | R | Our plan, decision 24 |
| 10 | Staff see when each resident last talked to Dost | B | Guardian view "last talked" (test plan K2) |
| 10 | Super spreaders idea | V | Masterclass, 25 Nov 2026 (`docs/masterclass-notes.md`) |
| 10 | Super-spreader names; date for the first 100 paying families | — | **[Vinay to fill]** |

## Found today, not on the slides

- **JunoDost** (Product Hunt): a voice-first AI companion for seniors. Close to our name and idea. A judge is unlikely to know it, but Vinay should know it exists.
- Picovoice's free tier reportedly ended 30 Jun 2026 (Home Assistant forum, second-hand), so the deck names openWakeWord instead.
