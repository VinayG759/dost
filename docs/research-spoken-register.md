# Research: how people really speak vs how voice AI speaks

Saved 26 Nov 2026 for Vinay's deep dive after the hackathon. Each point is marked **[verified]** with a source, **[our evidence]** from our own tests, or **[our reasoning]**.

## The core idea: diglossia
Many Indian languages have two forms that differ a lot: the **written/literary** form (news, books, textbooks) and the **spoken/colloquial** form people actually use. Kannada and Tamil are classic examples.

## What's known
- In most Indic languages, the spoken style differs significantly from the literary one. Training data is mostly formal, so models do worse on colloquial or dialect speech. **[verified]** [Rethinking Indic AI (arXiv)](https://arxiv.org/pdf/2607.06544)
- A developer building Kannada TTS for his family found pure Kannada script produced newsreader-style formal speech that felt unnatural; models trained on news and books sound like newsreaders. **[verified, single practitioner]** [DEV Community](https://dev.to/agent_paaru/three-tries-to-get-kannada-tts-right-on-a-smart-speaker-heres-what-i-learned-5d9a)
- Sarvam says models trained on newspapers and books "don't represent how Indians actually communicate"; ignoring formal vs spoken Tamil gives "technically correct but culturally tone-deaf" output. They added a simplification step for text that is read aloud. **[company's own claim]** [Sarvam, Mayura blog](https://sarvam.ai/blogs/blog-mayura)
- Related problems: romanised Kannada is read as English with hints; sounds like Telugu retroflexes and Tamil "zha" collapse in baseline TTS (a phonetic problem, not register). **[verified, preprints]** [svara-TTS](https://huggingface.co/blog/kenpath/svara-tts-open-multilingual-speech-for-india), [arXiv 2505.18609](https://arxiv.org/html/2505.18609v2)

## What we found ourselves (Dost, Nov 2026)
- Sarvam's *transcribe* mode turned Gangamma's "baala" into textbook "bahala"; even *verbatim* wrote Vinay's "aar / ond / aathyalla" as "aaru / ondu / aagideyalla". The tools lean toward the formal form. **[our evidence]**
- Sarvam heard Gangamma's speech with Gulbarga-side forms ("-aithi") that the family doesn't use. **[our evidence, 23 s sample]**

## The deeper layer: who is speaking to whom
Beyond formal vs spoken, Kannada changes with the relationship:
- **Family vs stranger:** "nin / nodu / helu" (family) vs "neevu / nodi / heli" (stranger).
- **Elder vs younger:** "-oge" commands ("maadoge") are fine from elders to the young, and rude the other way.
- **Some clipped commands are rude** ("hel"), others fine ("tago"), with no simple rule.
- **Address terms** carry the relationship ("Ajji").

One search found **no industry discussion of this relationship layer** in voice AI. That's a single search, not proof nobody works on it. **[our reasoning]**

## Why it could matter (for a future product or research)
- Most voice AI sounds like a polite stranger or a newsreader. Older and less-literate users understand the spoken, family register far better. **[our reasoning, from Vinay's family]**
- The hard-to-copy part isn't the model; it's **knowledge of how real families talk**, collected by ear: never-say lists, relationship-aware word choice, regional variety (Bengaluru vs Chitradurga vs Gulbarga). That's the "cornered resource" the masterclass described. **[our reasoning]**

## Questions to explore later
1. Can register (family / stranger / elder / younger) be described as rules, or does it need real conversation data?
2. How much do older users' comprehension and trust actually improve with spoken-family register vs formal? (A measurable study with real users.)
3. Which datasets of *colloquial* Kannada and other Indic speech exist (e.g. AI4Bharat, IndicVoices)? Do they label register or relationship?
4. Can a speech-to-text model be tuned to keep the speaker's real words instead of tidying them?
5. Does the same family/stranger layer exist in Hindi (tu / tum / aap), Tamil, Telugu, and can one approach cover them?

## Our working files
- `spoken-kannada-guide.md`: word pairs and the never-say list
- `dost-scripts.md`: Dost's lines in the family register
- `decisions.md`, rules 4a–4e
