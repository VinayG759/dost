# Masterclass notes: "Build Your Hackathon Prototype LIVE"

- Video: https://www.youtube.com/live/zcuAyQ0ZbEg (2 h 3 min, streamed around 25 Nov 2026)
- Speaker: **Rahul Mathur**, founder turned VC, VP at a VC fund investing in enterprise and prosumer AI. Previously founded an insurtech for small businesses (acquired 2023); studied statistics at Warwick; angel investor. Host: Palak (Scaler).
- Source: YouTube's auto-generated English captions, read in full. Names and numbers may carry caption errors.

## 1. Dates and logistics (these change what the hackathon page said)

| | Masterclass says | Main page said |
|---|---|---|
| Round 2 opens | **Fri 27 Nov** | 27 Nov |
| Round 2 closes | **Mon 30 Nov, end of day** | 29 Nov |
| Results | **3 Dec** | Shortlist 2 Dec |
| Finale | **13 Dec, Scaler campus, Electronic City, Bengaluru** | 13 Dec, campus not named |

- Round 1 "officially ends tomorrow" (said on the stream). Late Round 1 submissions are allowed until Monday night, alongside Round 2.
- Round 2 selection and evaluation criteria will be shared when Round 2 opens.
- About **1 lakh registrations**; ₹30 lakh prize pool across the top 15 teams. He said "500 teams" will be selected for the finale (possibly a caption or speaking error; check the official announcement).

## 2. How a VC judges an early idea

**What AI changed:**
- Building is cheap; **taste** (from lived experience) is what's scarce.
- You can try many things, but don't put everything in the demo. He gave Wispr 30 ideas for his app and narrowed it to **4–5 features**.
- Because shipping is easy, **verification** (testing) is the bottleneck.

**What hasn't changed:**
- **One core insight** (Notion's idea): from living the problem, thinking deeply, talking to many customers.
- **Be empirical:** test with real users. He tested his app with two founder friends.
- **Not academic, not pixel-perfect:** a product that keeps evolving, not a PhD thesis.

**Frameworks he uses:**
- **Proven → Better → New** (Mark Pincus): a *proven* problem (you've seen people use a workaround, "jugaad"), a *better* way to do the same job with less time, energy or money, then take the user somewhere *new*.
- **Distribution** (Evan Spiegel, Snapchat): people obsess over product and forget distribution. Wispr and Scaler are distribution-first companies.
- **Four product risks** (Marty Cagan): value (will people use it?), usability (can they figure it out?), feasibility (can you build it?), viability (will it reach users?). For the hackathon, **obsess over value and usability**. Feasibility is mostly solved by AI tools. Viability can wait, but not for long.
- **Usability can't come from asking AI to test it.** Put it in front of a target user and **watch them in person, not on Zoom**.
- **Double diamond:** start broad (discover), pick one user (define), try several solutions (develop), ship one (deliver).

**Wispr's four questions for every hackathon idea:**
1. What problem are you solving?
2. Who is the user for whom it's especially painful?
3. How often does it happen, and to how many people? (Frequency and scale. Wispr Flow itself is used 40–50 times a day. People type 50–60 words a minute and speak 150–160.)
4. **Why now, and why voice?** Cheaper AI is a "why now", but not the best one; tie it to your core insight.
5. (Plus) **Alternatives:** the best ideas come from watching people struggle with a workaround.

**Biggest pitching mistakes (about 5 in 10 pitches die here):**
1. **No real core insight.** "ChatGPT insights" like "a McKinsey report says 54%…" don't count. He wants what *you* learned from customers: a workaround, a pain that isn't obvious online.
2. **No distribution plan:** how you get it to customers cheaply. Ideate, build and plan distribution **in parallel**, not one after another.

**Defensibility:**
- Early on, the only lasting edge is a **"cornered resource"**: founders who lived the problem, are obsessed with it, and ship relentlessly. IP rarely protects software. Followers can be bought.
- **Moats are dug every day**, not found.

**Think big:**
- His example app could become "as big as Gong" (a $4.5 billion company that coaches salespeople from call recordings).
- Show how a narrow first user generalises to a universal need (investors → teachers, salespeople, managers).
- First 10 users should include **"super spreaders"**: well-connected power users who tell the next 10.
- Plan for **motivation**: health, education and fitness products lose users once the eager early adopters are done.

**Why voice:**
- Voice is a personal, trusted channel, especially for feedback and coaching.
- Spoken input captures far more of what people mean than typing does.
- Output: voice for coaching and education, text for information that's faster to read. His app does both: the hard truth in voice, the detail in text.

## 3. The live case study: "Blind Spot"

- A voice-first AI coach for junior investors, who rarely get feedback because partners are rarely on their calls.
- **Input:** a call transcript (pulled from the Wispr Flow note-taker through MCP, a standard way for AI tools to connect to other apps) or a recording made in the app.
- **Output:** spoken feedback plus written detail, citing which mental model each point comes from.
- **Secret sauce:** a library of **31 investing mental models** he collected over 5–6 years from podcasts, newsletters and conversations, stored in Notion. *"It's not a transcription tool."*
- Built in about **2 hours** with Codex (OpenAI's coding agent), a Railway back end, and the OpenAI API. Green colour theme.
- The live demo **partly failed**: Codex had silently capped recordings at 2 minutes, microphone permission wasn't granted, and earphones broke Chrome's audio. The preloaded sample worked. The live-recorded meeting never finished transcribing.

## 4. How to build with an AI coding agent (his process)

1. **Brainstorm with the agent first:** "What should I think through? What infrastructure? What can you do for me?" Most QA problems come from skipping this.
2. **Brain-dump the whole spec by voice** (with Wispr Flow): features, the demo flow, preloaded sample data, loading states, colours, deploy target, "don't expose my keys", "keep transcripts private", "send me the URL".
3. **Preload demo data** so you never have to run a 45-minute live scenario on stage.
4. **When the agent says it can't do something, ask what tool or access it needs.**
5. Agents configure services for you, but set up accounts and credentials beforehand.
6. **Always have a backup demo.** "Most demos don't work."
7. **Guardrails:** tell the agent it's a demo, and that it must not push to production without your permission. Ask it to follow good software-engineering principles (and load them into its memory). Expect builds to fail 10–20 times a day.
8. **Security:**
   - check no keys are exposed (look in the browser's Inspect panel)
   - put spending limits on anything billed per use
   - have a developer friend poke at it
   - have **another AI review it** (he builds with Codex and asks Claude to "poke all the holes")
9. **Get consent before recording anyone's voice**, and send it only to secure servers.

## 5. Tools he recommended

- **Speech-to-text and text-to-speech: the Sarvam developer platform.** It comes with **free starting credits**, is cost-efficient, and is built for **code-switching** (mixing English with Hindi or regional languages).
- **Phone calls: Vobiz** (spelled V-O-B-I-Z) rents you a phone number and connects to Sarvam in "4 or 5 clicks".
- **He built a voice agent with Sarvam that calls his grandfather every Monday, Wednesday and Friday** to remind him to do reading exercises, because his grandfather is developing short-term memory loss.
- **Free or cheap builders:** **Emergent** (comes with credits). Codex, Replit, Lovable and Claude are all fine. **OpenRouter** for free model options. The OpenAI developer platform has **no** free credits.

## 6. What makes a voice product memorable (vs a basic speech → AI → speech wrapper)

- **Three measures, traded off against each other: texture** (human-like, not robotic), **latency** (ideally near-real-time, both sides able to talk at once), **cost**.
- **But don't over-obsess on voice quality.** Ordinary users (he cited his grandparents) happily listen to hours of AI-voiced content. Judges care more about **the idea, why it's unique, and the path to a billion users**. "You're not building a voice AI research lab."
- **Regional phrasing:** use speech recognition built for mixed languages (Sarvam). He hadn't tested his grader for bias against accents or styles.

## 7. Closing advice

- **"Make something people want"** (Y Combinator).
- Test with people who actually have the problem, **not your family**, who won't be brutally honest.
- He built his app in 2–3 hours; teams have 2–3 days.

## What this means for Dost [our reasoning]

- **Round 2 deadline is Monday 30 Nov, end of day**, one day later than we had. Results are on 3 Dec.
- **Strong validation:** the speaker built almost Dost's core use case for his own grandfather (a voice agent that calls an older relative with memory loss, built on Sarvam). Our lived insight (Gangamma) is exactly the "core insight" he wants. It also means the idea isn't unthinkable. **What makes Dost different** has to be clear: the doctor's instructions, medicines by look, "Idu sarina?", the son's approval, and the quiet-day check.
- **Sarvam is confirmed** as the practical choice for Indian languages and code-mixing, with free credits. **Vobiz** is an option for the later "call Dost from any phone" feature.
- **His advice matches our rules:** 4–5 features in the demo (feature freeze); test in person with real users (Gangamma); preload demo data; keep a backup demo; never push to production unasked; cross-review with a second AI.
- **Tension to decide:** he says don't over-invest in voice texture for a hackathon, while we set the Plivo call as our bar. For older users who don't understand standard speech, clarity matters more than for his audience. That's a judgement call for Vinay.
