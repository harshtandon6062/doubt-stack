# Research: could Doubt Stack v2 be a fork of T3 Code?

Ticket: [11 — Could v2 be a fork of T3 Code?](../issues/11-fork-t3-code.md) · Map: [Doubt Stack v2](../map.md)
Researched: 2026-11-05. Builds on the ticket 03 research, `product-terms.md` on branch `research/product-terms` ([03](../issues/03-product-terms.md)), and does not repeat it.

> **Not legal advice.** Question 7 is a reading of Anthropic's published terms by a coding agent. Confirm with Anthropic before shipping to other people.

## Sources

Code citations are `path:line` in [pingdotgg/t3code](https://github.com/pingdotgg/t3code) at commit **`67eebaca23f8f7bc46e8817434087fc9c5acf8e3`** (5 Nov 2026), cloned with `--depth 200`. To open one, use `https://github.com/pingdotgg/t3code/blob/67eebaca23f8f7bc46e8817434087fc9c5acf8e3/<path>#L<line>`. The code was read, not run.

- [T1] `LICENSE` · [T2] `README.md` · [T3] `CONTRIBUTING.md` · [T4] `docs/user/faq.md`
- [T5] `docs/internals/overview.md` · [T6] `docs/internals/providers.md` · [T7] `docs/internals/context-handoffs.md` · [T8] `docs/orchestration-v2/thread-lineage-and-context-transfer.md`
- [T9] `docs/user/providers-claude.md`, `providers-codex.md`, `cursor.md`, `providers-opencode.md`, `providers-antigravity.md`, `providers-kiro.md`, `providers-pi.md`, `providers-muse.md`, `providers-fx.md`, `providers-acp.md`
- [T10] `docs/user/composer.md` · [T11] `docs/user/thread-sidebar.md` · [T12] `docs/user/usage.md` · [T13] `docs/user/portable-handoffs.md`
- [T14] `docs/user/remote-access.md` · [T15] `docs/internals/remote.md` · [T16] `docs/internals/t3-connect.md`, `docs/operations/connect-setup.md` · [T17] `docs/user/guest-links.md`
- [T18] `docs/internals/open-source-licenses.md`, `docs/user/open-source-licenses.md` · [T19] `docs/internals/assistant-citations.md`
- [T20] code: `apps/server/src/provider/builtInDrivers.ts`, `apps/server/src/textGeneration/TextGeneration.ts`, `packages/provider-core/src/server/textGeneration.ts`, `apps/server/src/textGeneration/ClaudeTextGeneration.ts`, `apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts`, `apps/server/src/config.ts`, `packages/contracts/src/settings.ts`, `apps/server/package.json`, root `package.json`, `pnpm-workspace.yaml`, `apps/*/package.json`
- [T21] Git history and tags: `git log` of the 200 newest commits; `git ls-remote --tags https://github.com/pingdotgg/t3code` (tag dates from `git log -1 <tag>`). The GitHub REST API was blocked from this session, so stars, issue counts and release notes were not read.
- [A1] Anthropic Usage Policy, effective 12 Nov 2026: https://www.anthropic.com/legal/aup (fetched 5 Nov 2026)
- [A2] Claude Code, Legal and compliance: https://code.claude.com/docs/en/legal-and-compliance (fetched 5 Nov 2026)
- [A3] Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview (fetched 5 Nov 2026)
- [A4] `@anthropic-ai/claude-agent-sdk` package: https://registry.npmjs.org/@anthropic-ai/claude-agent-sdk/latest (licence field) and https://unpkg.com/@anthropic-ai/claude-agent-sdk@0.3.316/LICENSE.md
- [R03] Ticket 03 research: `git show origin/research/product-terms:.scratch/doubt-stack-v2/research/product-terms.md`

## Short answer

**For Harsh's own use: possible, but a poor trade. For a product: no.**

- The licence is no obstacle. It is MIT, so a fork only has to keep the copyright notice [T1].
- The plumbing is far bigger than the job. T3 Code is a coding-agent control surface of roughly a million lines of TypeScript (server, web, desktop, mobile, relay), built on Effect 4, and it changes about 100 times a day [T20, T21]. Doubt Stack needs one thing from it: "send this prompt to Claude on my plan and stream the answer back." That path is reachable, but it sits behind threads, projects, an event-sourced orchestrator, MCP orchestration tools and Claude Code's own coding system prompt [T5, T20].
- The plumbing does not fit doubts well. There is no "one-off completion with my own context" call. The closest fits are a new thread whose first message is the curated prompt (this works, at the cost of a thread, a scratch folder and a coding-agent persona per doubt) or a fork from a response, which carries the whole conversation instead of curated context [T7, T8, T11, T20].
- The phone path does not carry over. The official phone app and app.t3.codes ship upstream's UI, so a fork that replaces the UI needs its own hosted web client or mobile build, or a phone browser pointed at the home machine over Tailscale or the LAN [T14, T16].
- On terms: personal use on Harsh's own plan follows the same pattern as running Claude Code, so the risk is low. Shipping it to others stays in the grey zone that ticket 03 found, and the 12 Nov 2026 Usage Policy clause applies directly to that case [A1, A2, R03].

*Inference:* if what Harsh wants is "my subscription, my machine, a reading view," a small local server that runs `claude -p` or the Agent SDK directly (the same calls T3 Code makes) gives him the same plumbing at a few hundred lines, without carrying a coding IDE.

## Findings

### 1. Licence and fork terms

- **MIT.** "Copyright (c) 2026 T3 Tools Inc." The only condition is: "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software" [T1, lines 1–13]. `apps/server/package.json` declares `"license": "MIT"` (line 4). The nested licences checked (`native/libghostty-vt`, the ghostty terminal font, two Expo and Bluesky mobile modules) are also MIT.
- **No copyleft.** A fork may be closed source, sold or relicensed. It does not have to publish its changes.
- **Third-party notices.** The build creates a `third-party-licenses.json` and fails if a bundled package lacks licence text [T18]. A fork that keeps the build keeps this behaviour.
- **The project invites forking.** The README says "If we ever go the wrong direction, we want you to have everything you need to fork" [T2, line 11], and the FAQ says "Truly 100% open source. If we go the wrong direction, fork it" [T4, line 18].
- **Not covered by MIT:**
  - The **Claude Agent SDK** it depends on is not open source: "© Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements" [A4]. The SDK is governed by Anthropic's Commercial Terms [A3].
  - Names: the repo states no trademark policy for "T3". *Inference:* a fork should use its own name. Anthropic's branding rules say a product must "not appear to be Claude Code or any Anthropic product" [A3].
  - Hosted services: T3 Connect is "disabled in a fresh clone". Its sign-in (Clerk) and relay belong to T3 Tools, and a fork that wants them must deploy its own [T16].

### 2. Architecture and what a fork would keep

**Stack** [T20]: a pnpm monorepo (Node 26.12.1, pnpm 12, Vite+), written in TypeScript on **Effect 4.1.2**.

| Part | What it is | Size (non-test `.ts/.tsx` lines, rough) |
| --- | --- | --- |
| `apps/server` (npm package `t3`) | Node server. It owns provider processes, terminals, Git and files. HTTP + WebSocket RPC. SQLite state at `<stateDir>/statev2.sqlite` (`config.ts:148`). Serves the built web client. | ~252k |
| `apps/web` | React 19 SPA: TanStack Router, Zustand, Tailwind 4, react-markdown. Chat UI in `src/components/chat` (~37k lines alone). | ~292k |
| `apps/desktop` | Electron 44 shell that bundles the server. | ~43k |
| `apps/mobile` | Expo 58 / React Native 0.88 app, iOS and Android. | ~148k |
| `packages/*` | `contracts` (RPC schemas), `client-runtime` (shared connection and state for web and mobile), `provider-core` (adapter interface), one `provider-*` package per agent, source-control and secret providers, `ssh`, `tailscale`. | ~295k |
| `infra/relay` | Cloudflare Worker relay for T3 Connect. | not counted |

**How the UI is separated from providers** [T5, T6]:
- "Provider processes, terminals, Git, and project files belong to the server. Shared connection and domain state belongs in `packages/client-runtime`; clients supply platform services and UI." The RPC contract in `packages/contracts/src/rpc.ts` is the boundary [T5, lines 10–19].
- "Provider-specific behavior belongs behind an adapter. Orchestration works with normalized commands and events" [T5, lines 32–34]. The adapter interface is in `packages/provider-core/src/server/ProviderAdapter.ts`, and the per-provider v2 adapters are in `apps/server/src/orchestration-v2/Adapters/` [T6].
- Orchestration is event-sourced. An orchestrator decides events, `EventSink` commits events and projections in one SQLite transaction, and an effect worker runs the provider calls afterwards [T5, lines 45–59].

So the separation is clean: a fork could in principle keep `apps/server` + `packages/*` and replace the chat timeline in `apps/web`.

**What a reading view with tap-to-anchor doubts would need.** These are inferences from the code and docs:

- **Kept as is:** provider drivers and auth, the Claude adapter (Agent SDK, streaming), thread storage, the WebSocket RPC and reconnect logic in `client-runtime`, and provider setup screens.
- **Rewritten:** the chat timeline and composer in `apps/web/src/components/chat` (where the reading view goes), plus the matching mobile screens if the phone app is kept. Doubt Stack's own model (a tree of doubts, each with an anchor `{turn, block, start, end, quote}`, labels like "2.1", folding) has no counterpart in `contracts`. It would be a new projection or a client-side layer that maps each doubt to a T3 thread.
- **A near neighbour to reuse:** web and desktop can already "select text within one assistant response and choose **Cite in composer**", which sends the quote and a comment to the agent and can navigate back to the source [T10, lines 127–144]. The selectors are offsets into rendered text measured in UTF-16 units. They "cannot be applied to raw Markdown", and repeated text needs a context match [T19]. That is v1's anchor problem, already solved for one quote at a time. Mobile does not create citations [T10, line 143].
- **The mismatch: no one-off completion with custom context.**
  - The only non-conversation call is `TextGeneration`, and it is a fixed set of operations: commit message, PR content, branch name, thread title and review guide (`TextGeneration.ts:42–47`; interface `provider-core/src/server/textGeneration.ts:100–120`). For Claude it spawns `claude -p --output-format json --json-schema … --tools "" --permission-mode dontAsk`, without streaming (`ClaudeTextGeneration.ts:203–229`). A fork could add a `generateDoubtAnswer` operation, but it would have to implement it for each driver it keeps.
  - Conversations run through the Agent SDK `query()` with `includePartialMessages: true` and `systemPrompt: { type: "preset", preset: "claude_code", append: <T3 runtime instructions + orchestration MCP instructions> }` (`ClaudeAdapterV2.ts:1833–1896`). Every thread therefore talks to Claude Code's coding persona, with its tools and T3's MCP tools attached. A tutor prompt can only be appended, through launch arguments or an append-system-prompt file (`ClaudeAdapterV2.ts:1793–1796`).
  - Threads can run "without a project" in a scratch folder under `~/.t3/scratch`, one folder per thread, kept after the thread is deleted [T11, lines 27–41]. *Inference:* each doubt as its own thread, whose first message is v1-style curated context, is workable but leaves a folder and a full agent session behind per doubt.
  - Forks ("Fork from this response", `apps/web/src/components/chat/TimelineAssistantRows.tsx:121`) and provider handoffs carry the whole conversation up to the source point, either natively (Claude `forkSession`, `ClaudeAdapterV2.ts:43`) or as a "budgeted selection" of history [T7, T8, T13]. That is the opposite of v1's deliberate "ancestor chain only, siblings left out" context.

*Estimate (inference):* a fork keeps most of the server and packages unchanged but has to understand them. The new work is a reading view (web, and mobile if wanted), a doubt-tree layer, and either a new text-generation operation per provider or a "thread per doubt" convention with a tutor system prompt and tools turned off. Rebasing that onto upstream (question 6) is the larger ongoing cost.

### 3. Providers today and how each authenticates

The server registers **11 drivers** (`builtInDrivers.ts:33–45`). The README names seven ("Codex, Claude, Cursor, Grok Build, OpenCode, Google Antigravity, and fx") [T2, line 5]. The other four are Kiro, Pi, Muse Code and a generic ACP Registry driver.

| Driver (id) | What runs | Authentication |
| --- | --- | --- |
| Claude (`claudeAgent`) | `@anthropic-ai/claude-agent-sdk` ^0.3.316 (`apps/server/package.json:37`) driving the user's `claude` binary (default `binaryPath` `"claude"`, `contracts/src/settings.ts:716`). Text generation spawns `claude -p`. | "T3 Code uses Claude Code's login and configuration": `claude auth login` (subscription), or an API key or other endpoint through the instance's environment variables. Several accounts are supported through `CLAUDE_CONFIG_DIR` [T2, line 19; T9 providers-claude]. The server reads `subscriptionType` / `apiKeySource` to label the account (`ClaudeProvider.ts:146–185`). |
| Codex (`codex`) | Codex CLI app-server | Either "Connect with ChatGPT", which is a T3-managed OAuth flow ("sign in on OpenAI and allow sharing of your ChatGPT plan"), or an existing `codex login` [T9 providers-codex]. |
| Cursor (`cursor`) | Official `@cursor/sdk`, local-agent runtime | Browser sign-in in T3 settings or `CURSOR_API_KEY`; "A paid Cursor plan" is required [T9 cursor.md]. |
| Grok Build (`grok`) | Grok CLI over ACP | `grok login`, or `XAI_API_KEY` [T2, line 21; `packages/provider-grok/src/server/status.ts:66, 556`]. |
| OpenCode (`opencode`) | OpenCode 1.x or 2.x server (local or external) | `opencode auth login`. The models and keys are whatever OpenCode is configured with [T2, line 22; T9 providers-opencode]. |
| Antigravity (`antigravity`) | Google's Antigravity ACP agent, installed by T3 | Google account sign-in, Gemini Enterprise, Gemini API key, or Vertex AI / Agent Platform [T9 providers-antigravity, lines 38–43]. |
| fx (`fx`) | fx CLI | `fx login` on the server machine [T2, line 24; T9 providers-fx]. |
| Kiro (`kiro`) | Kiro CLI V3 engine | `kiro-cli login`, or `KIRO_API_KEY` on Pro and higher [T9 providers-kiro]. |
| Pi (`pi`) | Pi coding agent in RPC mode | Pi's own `/login` or a model-provider API key [T9 providers-pi]. |
| Muse Code (`muse`) | Meta's Muse CLI, off by default | `muse login`, or `META_API_KEY` [T9 providers-muse]. |
| ACP Registry (`acpRegistry`) | Any agent from the ACP Registry, or a local ACP command | Each agent's own sign-in [T9 providers-acp]. |

So "every AI provider" means "every coding-agent CLI or SDK". T3 Code has no direct client for the Anthropic, OpenAI or Gemini API. An API key reaches a model only through one of these agents.

**Streaming: yes.** The Claude adapter sets `includePartialMessages: true` (`ClaudeAdapterV2.ts:1843`) and coalesces text deltas (`Adapters/ProviderTextDeltaCoalescer.ts`). Guest viewers "see your messages and the agent's replies as they stream" [T17, lines 3–5]. The text-generation path does not stream (see 2).

### 4. What comes free, and what is missing

| Feature | In T3 Code? | Notes for Doubt Stack |
| --- | --- | --- |
| Sessions and history | Yes | Server-side SQLite (`statev2.sqlite`) with event-sourced projections. The raw event log keeps "about a day of history", but projections are kept [T5, lines 61–62]. History lives on the machine that runs the server, not in the cloud. |
| Storage | Yes, local | See above. No cloud sync. Each environment owns its own state [T15]. |
| Web search | Yes, through the agent | The Claude adapter parses `WebSearchOutput` into `OrchestrationV2WebSearchResult` (`ClaudeAdapterV2.ts:3091–3460`). Search is Claude Code's own `WebSearch` tool, so ticket 05's notes on `claude -p` apply. |
| Cost tracking | Yes, as estimates | **Usage** shows tokens, cache savings and "estimated API-equivalent cost … These estimates are not your subscription bill." Text-generation runs are not counted for Claude Code 2.0.63+ [T12, lines 9–21]. |
| Forking a conversation | Yes | "Fork from this response", native for Claude, otherwise a portable handoff [T7, T8, T13]. This may fit the map's "Forking a Lesson" item. |
| Quote a passage to the agent | Yes, web and desktop | "Cite in composer" [T10]. See 2. |
| Compaction of long threads | Yes | Auto-compact settings and `/compact` [T9 providers-claude]. This bears on the map's "Long Lessons" item. |
| Sharing a thread | Beta | Guest links let someone "follow one thread … and ask the agent questions, with no account". Requires T3 Connect [T17]. See 7 for why this matters. |

**Missing for Doubt Stack:**
- A **one-off completion with caller-built context**. See 2. Everything is either a thread continuation, a fork of the full history, or a fixed text-generation operation.
- A **tutor persona**. Claude always runs with the `claude_code` preset system prompt plus T3's orchestration instructions, with tools available (`ClaudeAdapterV2.ts:1881–1896`). *Inference:* to get a tutor, the fork has to change these options, for example by turning tools off and replacing the preset.
- The **doubt tree**: nested doubts anchored to passages, labels, fold state, and export as revision notes. None of these exist.
- **Model tiers per call** like v1's `quick` / `default` exist only as a per-thread model picker.

### 5. Devices

- **Runs on a computer.** The server (`t3`, `npx t3`) or the Electron desktop app, which "bundles a server", runs on macOS, Windows or Linux [T2, lines 26–96; T5, lines 3–6]. The provider CLIs must be installed and signed in on that machine.
- **Phone and web reach that computer remotely. Nothing is hosted.** There is an iOS and Android app and a web app at app.t3.codes [T2, line 3]. They are clients only: "The environment owns providers, execution, files, and durable state. Direct access, Tailscale, SSH, and T3 Connect change how the client reaches that server; they do not introduce another execution model" [T15]. "That machine must stay running and reachable while you work" [T14, lines 3–4].
- **Routes:** T3 Connect (Clerk sign-in plus a Cloudflare tunnel; free for up to 3 machines, more with a paid T3 Chat plan) [T14, lines 6–65; T4, line 28], LAN or Tailscale pairing by QR or link [T14, lines 67–100], and SSH from the desktop app.
- **What a fork gets.** *Inference:*
  - The official phone app and app.t3.codes would show upstream's chat UI, not the fork's reading view, and only while the RPC contract stays compatible.
  - A fork's phone path is a phone browser opening the fork's own server over Tailscale or the LAN. This works because the server serves the web client (`apps/server/src/http.ts:518–590`), and the docs say "For a plain HTTP LAN endpoint, use the direct pairing URL in a browser" [T14, lines 204–206].
  - A store app or T3 Connect-style relay would mean running Harsh's own Expo/EAS builds and his own Clerk and relay [T16].
- The map treats phone use as "nice to have, not a must", so a phone browser over Tailscale is enough.

### 6. Health of the project

- **Very active.** The 200 newest commits span 3 Nov to 5 Nov 2026 (122, 51 and 27 per day; 5 Nov was partial) [T21]. PR numbers are past #31,000 (for example #31266 on 5 Nov). The nightly build counter is at 4205 (`v0.1.8-nightly.20261105.4205`).
- **Frequent releases.** The first tag `v0.0.0-alpha.1` is from 1 Mar 2026. `v0.1.0` came on 15 Oct 2026, and `v0.1.4`, `v0.1.5`, `v0.1.6` and `v0.1.7` followed on 28 Oct, 29 Oct, 31 Oct and 3 Nov. The repo has 803 tags in all, mostly nightlies [T21].
- **A small core team.** In the sampled window, three authors made 137 of 200 commits (Alex Southwell 68, Julius Marminge 42, shivam 27) [T21].
- **Still unstable by its own account:** "We are very very early in this project. Expect bugs." It is "(mostly) not accepting contributions yet" [T2, lines 100–102]. Features need "explicit maintainer approval", and "Unsolicited features, opinionated rewrites … are not" accepted [T3, lines 9–20]. So Doubt Stack changes would not go upstream.
- **Large refactors land often.** Examples from 4 Nov: "errors are Schema.TaggedError, not Data.TaggedError" (#31216), "Effect code reads env through HostProcess.Environment" (#31218), and a still-running "orchestration-v2" migration with legacy importers [T5; T21].
- *Inference:* keeping a fork in step is hard. At about 100 commits a day, with sweeping refactors in the server and contracts that a fork depends on, a rebase every few weeks would mean real conflict work in the parts Doubt Stack changes (chat UI, contracts, text generation). That is a poor fit for "a few sessions a week". The realistic alternative is to freeze on one tag and pull fixes by hand, which gives up the reason for forking: upstream keeping up with provider changes.

### 7. Terms: personal use versus shipping to others

This builds on [R03]. The two Anthropic pages were rechecked on 5 Nov 2026. The wording ticket 03 quoted is unchanged, except that the plan list now includes **Ultra** ("Free, Pro, Max, Ultra, Team, and Enterprise") [A2].

**Personal use (Harsh, his own Pro or Max plan, his own machine): low risk.** *Inference:* this is the case the docs allow.
- "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription" [A2].
- A fork drives the unmodified `claude` binary through Anthropic's SDK. Login happens through `claude auth login`, which is Anthropic's own flow, and T3 Code never handles Claude tokens [T9 providers-claude].
- The 12 Nov 2026 Usage Policy bans services that "Resell, proxy, or otherwise provide access to Claude through unauthorized means, including services that route requests through consumer subscriptions or misrepresent the product or client being used" [A1]. A tool Harsh runs for himself on his own plan provides access to no one else.
- Limits: "Advertised usage limits … assume ordinary, individual usage of Claude Code and the Agent SDK" [A2]. A study reader's volume is ordinary.
- Keep guest links off. Guest links let a person with "no account" "ask the agent questions" on the owner's machine [T17]. That is the AUP's "provide access to Claude … through consumer subscriptions" to someone else. *Inference:* sharing a study thread with a friend this way would cross the line.

**Shipping to others (each user runs the fork on their own plan): grey, as ticket 03 found, and more exposed after 12 Nov.**
- Against:
  - "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication … Anthropic does not permit third-party developers … to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users" [A2].
  - "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK" [A3]. A Doubt Stack fork *is* an Agent SDK product.
  - The SDK is used under the Commercial Terms "including when you use it to power products and services that you make available to your own customers and end users" [A3].
- For: the same "unmodified Claude Code binary with their own Claude subscription" sentence [A2], and the fact that T3 Code ships this pattern publicly today. *Inference:* that shows Anthropic tolerates T3 Code, not that it approves it, and no approval is stated anywhere in the repo [R03].
- The new clause is aimed at exactly this kind of "service". A free, local, open-source fork with no relay and no guest links is the most defensible version, but it is still not clearly allowed.
- **Clean ways to ship.** The same fork would be clearly allowed if Claude were reached with each user's **own API key** (Claude's driver already accepts one through environment variables [T9 providers-claude]), or with other providers' own sign-ins under their own terms. The Codex, Cursor, Gemini and other terms were not researched here.
- Branding rules apply either way: no "Claude Code" in the product name, and do "not appear to be Claude Code or any Anthropic product" [A2, A3].

## Open / unverified

- **GitHub metadata not read:** stars, open issues, release notes and contributor totals. The GitHub API was blocked from this session. Health figures come only from git history and tags.
- **Line counts are rough.** They are `wc -l` over non-test `.ts/.tsx` files, so they include generated files and blank lines. Treat them as an order of magnitude.
- **Not tested:** whether a T3 thread can run Claude with tools fully off and a replaced system prompt without patching the adapter. The code shows `tools` and `systemPrompt` built per thread (`ClaudeAdapterV2.ts:1837, 1881`), but the app was not run.
- **Not checked:** whether app.t3.codes or the official phone app can load a fork's UI. The inference is no. They ship upstream's client.
- **Not researched:** terms for non-Anthropic providers (OpenAI ChatGPT plan sharing, Cursor, Google), and whether T3 Code has any arrangement with Anthropic.
- **Question for Anthropic, carried over from ticket 03:** does a free local app built on the Agent SDK that drives the user's own `claude` binary on their own plan fall under the 12 Nov 2026 clause "services that route requests through consumer subscriptions"?
