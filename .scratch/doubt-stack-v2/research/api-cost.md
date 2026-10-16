# What does a typical Lesson cost on the paid API?

Ticket: [issues/04-api-cost.md](../issues/04-api-cost.md) · Researched 2026-10-16 · Prices taken from Anthropic's pricing page that day.

## Answer in brief

- **Typical Lesson** (5 main-line Turns, 15 doubts nested up to 3 deep, 3 follow-ups, so 23 calls): about **54k input and 7k output tokens** on the older tokenizer (Haiku 4.5). On the newer tokenizer (Sonnet 5, Opus 5.5) that is about **70k input and 9k visible output**, plus whatever the model spends thinking (assumed 10–15k more). Doubts make up **about 78% of input**: each doubt re-sends the lesson.
- **Cost per Lesson with v1 prompts as they are (no caching):** Haiku 4.5 **$0.09**, Sonnet 5 **$0.38**, Opus 5.5 **$0.67**. With v1's own tier split (main line on Sonnet, doubts on Haiku) it is **$0.21**.
- **Prompt caching saves only 5–21%**, because v1 prompts break the cache prefix and a 5-Turn Lesson reuses little text. Output and thinking tokens cost more than input on Sonnet and Opus (about 60%+ of the bill), so the model and effort level matter far more than caching.
- **Per month** (one Lesson a day, 30 days): about **$2.70 on Haiku 4.5, $6.40 on the v1 tier split, $11 on Sonnet 5 and $20 on Opus 5.5** per student. For 100 students that is **$270, $640, $1,130 and $2,000** a month.
- **Pro/Max share: not documented.** Anthropic gives no token or dollar allowance for Pro or Max, only a 5-hour window, a weekly cap, and multipliers (Max = 5× or 20× Pro). The one documented conversion is that usage beyond the plan, paid as usage credits, is "billed at standard API rates". So the API figures above are also what a Lesson costs a subscriber who has run out of plan usage.
- New since the ticket was written: the docs now list **Haiku 5.5** ($0.10/$0.50 per MTok) and **Sonnet 5.5**, and Sonnet 5 and Haiku 4.5 are now "legacy". Haiku 5.5 would run a whole Lesson for about **$0.014**. See [Newer models](#newer-models-not-asked-but-material).

## 1. Token counts for a typical Lesson

### Method

I re-implemented `buildMainInput`, `doubtSummary` and `buildDoubtInput` (src/doubt-stack.html, lines 958–1040) in a Python script. It uses the real `MAIN_RULES` (653 chars) and `DOUBT_RULES` (729 chars) read from the source, and the same clip limits, labels, XML tags and wrapper text. The variable text is filled with placeholder strings of the assumed lengths, so the character counts are exact for those lengths. Characters are then converted to tokens:

- **Older tokenizer (Haiku 4.5): 3.5 chars/token.** Anthropic's glossary says a token is "approximately 3.5 English characters" on models before Claude 4.7.
- **Newer tokenizer (Sonnet 5, Opus 5.5, Sonnet 5.5, Haiku 5.5): 3.5 / 1.3 ≈ 2.7 chars/token.** The pricing and token-counting pages say "Claude 4.7 and later models … produce approximately 30% more tokens for the same text."
- I add 5 framing tokens per message.

I could not run the free `count_tokens` endpoint because this machine has no API key or `ant` login. All token figures are therefore estimates (see [Not verified](#not-verified)).

### Assumptions (one typical Lesson)

| Item | Value | Why |
|---|---|---|
| Main-line Turns | 5 | ticket's example |
| Topic question / follow-up questions | 80 / 120 chars | |
| Main answer | 2,800 chars (~450 words of markdown) | middle of MAIN_RULES' "250 to 600 words" |
| Doubts | 15: 9 at depth 1, 4 at depth 2, 2 at depth 3, spread 3/4/3/4/1 over the 5 Turns | ticket's example, "some nested two or three deep" |
| Doubt follow-ups | 3 (on depth-1 doubts) | each is one more call |
| Doubt question / answer | 80 / 600 chars (~100 words) | DOUBT_RULES: "usually 2 to 5 sentences" |
| Follow-up question / answer | 60 / 500 chars | |
| Quote / paragraph / text after it | 160 / 500 / 400 chars | one sentence; `anchorContext` clips the "after" text to 400 |
| "Notes for your tutor" setting | empty | adds its length to every call if filled |
| Thinking tokens (billed as output) | Haiku 4.5: 0 · Sonnet 5 and 5.5: 1,500 per main call, 400 per doubt · Opus 5.5: 1,000 / 300 · Haiku 5.5: 600 / 150 | **my assumption** (see below) |

Thinking: Haiku 4.5 does not think unless asked. Sonnet 5 runs adaptive thinking by default at effort `high`. Opus 5.5 always thinks, with default effort `medium`. Thinking volume per call is not documented, so treat those numbers as placeholders. Each extra 1,000 thinking tokens on all 23 calls adds $0.23 per Lesson on Sonnet and $0.46 on Opus. The artifact's `sample` docs also say `quick` "does not think first", while `default`/`complex` "think silently".

### Per-call working (characters sent, from the replayed prompt builders)

Main line (`buildMainInput`; each call re-sends all earlier Turns):

| Call | Input chars | Note |
|---|---|---|
| Turn 1 | 757 | rules + topic |
| Turn 2 | 4,471 | + Turn 1 Q&A + summary of 3 doubts |
| Turn 3 | 8,214 | |
| Turn 4 | 11,762 | |
| Turn 5 | 15,142 | Turn 1's answer now clipped to 2,500 (`k < i - 3`) |
| **Total** | **40,346** | output 5 × 2,800 = 14,000 chars |

Doubts (`buildDoubtInput`; each call re-sends rules + up to 4 main Turns + ancestor chain + anchor):

| Doubts on main Turn | Shared prefix (rules + `<lesson>`) | Depth-1 call | Depth-2 call | Depth-3 call |
|---|---|---|---|---|
| 1 | 3,639 | 4,932 | 6,465 | — |
| 2 | 5,268 | 6,561 | 8,094 | 8,999 |
| 3 | 6,897 | 8,190 | 9,723 | — |
| 4 | 8,526 | 9,819 | 10,776 | 11,681 |
| 5 | 8,566 | 9,859 | — | — |

The prefix stops growing after Turn 4 because only the last 4 main Turns are sent and earlier ones are clipped to 1,500 chars. Follow-up calls add about 660 chars to their doubt's first call. Over 18 calls, doubt input totals about 146,600 chars.

### Token totals per Lesson

| | Main input | Main output (visible + thinking) | Doubt input | Doubt output (visible + thinking) | **Total in / out** |
|---|---|---|---|---|---|
| Haiku 4.5 (old tokenizer) | 11.7k | 4.0k + 0 | 41.9k | 3.0k + 0 | **53.6k / 7.0k** |
| Sonnet 5 (new tokenizer) | 15.1k | 5.2k + 7.5k | 54.4k | 3.9k + 7.2k | **69.6k / 23.8k** |
| Opus 5.5 (new tokenizer) | 15.1k | 5.2k + 5.0k | 54.4k | 3.9k + 5.4k | **69.6k / 19.5k** |

## 2. Cost per Lesson

### Prices used ($ per million tokens, from the pricing page)

| Model | Input | 5-min cache write | 1-h cache write | Cache read | Output | Min cacheable prefix |
|---|---|---|---|---|---|---|
| Haiku 4.5 | $1 | $1.25 | $2 | $0.10 | $5 | 1,024 tok |
| Sonnet 5 | $2 | $2.50 | $4 | $0.20 | $10 | 1,024 tok |
| Opus 5.5 | $4 | $5 | $8 | $0.20 (0.05×) | $20 | 512 tok |
| Sonnet 5.5 | $2 | $2.50 | $4 | $0.10 (0.05×) | $10 | 512 tok |
| Haiku 5.5 (prompts ≤100k tok) | $0.10 | $0.125 | $0.20 | $0.01 | $0.50 | 512 tok |

Sonnet 5's $2/$10 was launch pricing, and the page now says it "is now the standard price". Batch pricing (50% off) does not apply because a Lesson is interactive.

### Results

| Configuration | v1 prompts, no caching | Restructured + caching | Saving |
|---|---|---|---|
| Haiku 4.5, all calls | **$0.089** | $0.070 | 21% |
| Sonnet 5, all calls | **$0.377** | $0.329 | 13% |
| Opus 5.5, all calls | **$0.668** | $0.563 | 16% |
| v1 tiers: Sonnet 5 main + Haiku 4.5 doubts | **$0.214** | $0.192 | 10% |
| Opus 5.5 main + Haiku 4.5 doubts | $0.321 | $0.292 | 9% |
| Sonnet 5.5 main + Haiku 5.5 doubts | $0.166 | $0.157 | 5% |
| Haiku 5.5, all calls | $0.014 | $0.012 | 17% |

Without thinking tokens (visible output only), Sonnet 5 would cost $0.230 and Opus 5.5 $0.460. Opus 5.5 cannot turn thinking off, so its real floor is effort `low`, not zero.

Where the money goes on Sonnet 5 (uncached): input is $0.14 (37%) and output plus thinking is $0.24 (63%). **Shorter answers or lower effort save more than caching does.**

### Why v1 prompts don't cache

The v1 artifact cannot use API prompt caching at all. `sample()` takes plain strings with no `cache_control`, and the `cache: false` passed at line 1052 switches off the artifact's own 5-minute *answer-replay* cache, which is a different thing. If the same prompts were ported to the API unchanged, three things would block cache hits:

1. **The main-line history is rewritten every Turn.** `doubtSummary()` is prepended only to the *latest* user message (`k === i`). In the next call that same message is re-sent as the bare question, so the prefix stops matching at the previous user message and nothing after the first Turn can be read back.
2. **Clipping slides.** An answer is sent in full until it is more than 3 Turns back, then clipped to 2,500 chars, so the text at that position changes. From Turn 5 on, this breaks the prefix as early as the first assistant message.
3. **Doubt prompts are one string.** The shared part (rules + `<lesson>`, identical for every doubt on the same main Turn) is joined to the per-doubt part (chain, quote, question) in a single user message. A cache breakpoint can only sit on a block boundary, so there is no place to cache only the shared part.

### What restructuring allows (the "cached" column above)

- **Main line:** make the history append-only. Store the exact `content` sent for each user Turn, doubt summary included, and replay it unchanged. Clip old answers once, at a fixed boundary, or not at all. Use automatic caching (top-level `cache_control`) with a **1-hour TTL**, because the gap between main-line Turns covers reading 450 words and asking several doubts, which is likely more than 5 minutes. Each call then reads the previous call's whole prompt at 0.1× (0.05× on Opus 5.5) and writes only the new tail at 2×. With only 5 Turns each written token is read 1–3 times, so the saving is small (Sonnet 5 main line goes from $0.157 to $0.152). It grows with longer Lessons.
- **Doubts:** split the first user message into two content blocks: block A is rules + `<lesson>` with `cache_control`, block B is the chain, anchor and question. Every later doubt on the same main Turn reads block A, which is 3.6k–8.5k chars, 55–87% of the doubt's input. Nested doubts could add a second breakpoint after the ancestor chain. Follow-ups read the whole first message. I used the 5-minute TTL, assuming doubts on one Turn come less than 5 minutes apart; each read resets the timer.
- **Limits:** caches are not shared across models, so a Sonnet main line and Haiku doubts never share entries. Changing "Notes for your tutor" changes the rules text and invalidates everything. Prefixes below the minimum (1,024 tokens on Haiku 4.5 and Sonnet 5) silently don't cache, which affects the first main Turn and some small prefixes.

## 3. Per month

One student, one Lesson a day for 30 days; and 100 such students.

| Configuration | Per student per month (uncached / cached) | 100 students per month (uncached / cached) |
|---|---|---|
| Haiku 4.5, all calls | $2.66 / $2.10 | $266 / $210 |
| **v1 tiers: Sonnet 5 + Haiku 4.5** | **$6.42 / $5.76** | **$642 / $576** |
| Sonnet 5, all calls | $11.31 / $9.86 | $1,131 / $986 |
| Opus 5.5 main + Haiku 4.5 doubts | $9.64 / $8.75 | $964 / $875 |
| Opus 5.5, all calls | $20.05 / $16.89 | $2,005 / $1,689 |
| Sonnet 5.5 + Haiku 5.5 | $4.98 / $4.72 | $498 / $472 |
| Haiku 5.5, all calls | $0.43 / $0.36 | $43 / $36 |

Costs grow roughly linearly with doubts. At v1 tiers one doubt call costs about $0.003 on Haiku 4.5 ($0.012 on Sonnet 5, $0.022 on Opus 5.5), and one main Turn about $0.031 on Sonnet 5 ($0.053 on Opus 5.5). A heavy day of 2 Lessons with 25 doubts each costs roughly 2.5× the "typical" row.

## 4. Share of a Pro or Max plan

**Not documented in tokens or dollars.** What Anthropic does say:

- Pro is $20/month ($17 billed annually). Max costs "from $100" and gives "5x or 20x more usage per 5-hour session than Pro". Pro gives "at least 5x" Free. (claude.com/pricing)
- Paid plans have "a session limit that resets every five hours, and weekly limits". Usage depends on "the length and complexity of your conversations, the features you use, which Claude model you're chatting with, and the effort level you've selected". No message or token count is given. (support: *How do usage and length limits work?*, *What is the Pro plan?*)
- Claude and Claude Code limits "are shared across Claude and Claude Code, meaning all activity in both tools counts against the same limits". (support: *Use Claude Code with your Pro or Max plan*)
- Usage credits beyond the plan "are billed at standard API rates". (support: *Manage usage credits*) **So once a subscriber is past the plan's limits, a Lesson costs the API price in section 2.**
- **Through the artifact:** a `sample` call "spends the VIEWER's own Claude usage", "as a chat message to the model that answers would". Tiers count as Haiku = `quick`, Sonnet = `default`, Opus = `complex`, and "the platform may serve a nearby cheaper tier when the viewer's plan lacks the one asked for". (artifact-capabilities `sample.d.ts`, contract 0.2.83) The docs don't say which model version backs each tier, or whether claude.ai applies prompt caching to `sample` calls.
- **Through `claude -p`:** this draws on the same pool. Each call also carries Claude Code's own system prompt, tool definitions and CLAUDE.md on top of the Lesson prompt, and the docs give no figure for that overhead. On a subscription Claude Code's prompt cache lives for one hour (five minutes once on usage credits), which softens repeated overhead. `/usage` reports per-session tokens and a list-price dollar estimate, which is the practical way to measure a Lesson here.

A rough frame, not a documented share: at v1 tiers a month of daily Lessons is about $6 of API-priced usage, compared with Pro's $20 price. But the plan's allowance is not given in dollars, and the 5-hour window is the limit a student will actually hit. A Lesson makes about 23 calls in roughly an hour, most of which carry 5–15k-character prompts.

## Newer models (not asked, but material)

The models overview now lists Fable 5.1, **Opus 5.5, Sonnet 5.5 and Haiku 5.5** as current, and Sonnet 5 and Haiku 4.5 as "legacy (still available)". Haiku 5.5 costs a tenth of Haiku 4.5 ($0.10/$0.50, rising to $0.50/$2.50 above 100k-token prompts, which no Lesson call reaches). It thinks adaptively by default at effort `medium`, and its 512-token cache minimum makes the small doubt prefixes cacheable. Opus 5.5 and Sonnet 5.5 cache reads are 0.05× rather than 0.1×. If v2 pays for the API, Haiku 5.5 for doubts is the obvious lever. Its answer quality for doubts is untested.

## Not verified

- **Token counts are estimates** from documented chars-per-token ratios, not `count_tokens` runs, because no API key was available. Real markdown, code blocks and non-English text will differ. To check, replay one real saved Lesson through `client.messages.count_tokens(model=..., messages=...)`, which is free (it has separate rate limits), once per model.
- **Thinking-token volumes are my assumption.** They are the single biggest uncertainty for Sonnet and Opus.
- The **Haiku 5.5 tokenizer** is inferred from "Claude 4.7 and later models use a newer tokenizer". The page does not name it.
- **Cache hit behaviour** (TTL fits, timing between doubts) is modelled, not observed.
- **Plan share** cannot be computed from public documentation.
- The bundled claude-api skill (cached 2026-06-24) lists Haiku 4.5's cache minimum as 4,096 tokens. The live prompt-caching page says 1,024. I used the live page.

## Sources

- `src/doubt-stack.html` lines 331 (tier defaults), 958–1040 (`MAIN_RULES`, `DOUBT_RULES`, `doubtSummary`, `buildMainInput`, `anchorContext`, `buildDoubtInput`), 1050–1053 (`sample` call, `cache: false`, `modelTier`).
- Pricing: https://platform.claude.com/docs/en/about-claude/pricing (model table, cache multipliers and footnotes, tokenizer note, batch, long-context).
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching (multipliers, minimum lengths, TTLs, no cross-model sharing, 4 breakpoints, automatic caching, 20-block lookback).
- Token counting: https://platform.claude.com/docs/en/build-with-claude/token-counting (free; ~30% more tokens on 4.7+ tokenizer).
- Glossary, "Tokens": https://platform.claude.com/docs/en/about-claude/glossary (~3.5 English chars/token on pre-4.7 models).
- Models overview: https://platform.claude.com/docs/en/about-claude/models/overview (current vs legacy, thinking and default effort).
- Claude Code costs: https://code.claude.com/docs/en/costs ("Thinking tokens are billed as output tokens"; Opus 5.5 can't turn thinking off; 1-hour cache on subscription; `/usage`).
- claude.com/pricing (plan prices and multipliers); support.claude.com articles 8325606 (*What is the Pro plan?*), 11647753 (*How do usage and length limits work?*), 11145838 (*Use Claude Code with your Pro or Max plan*), 12429409 (*Manage usage credits*).
- Artifact runtime `sample.d.ts`, contract 0.2.83, from the artifact-capabilities skill (cost to viewer, tier counting, `quick` doesn't think).
