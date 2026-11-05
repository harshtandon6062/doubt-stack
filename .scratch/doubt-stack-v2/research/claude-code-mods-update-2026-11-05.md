# Research update: Claude Code mods, what changed since 2026-10-16

Ticket: [01-claude-code-mods](../issues/01-claude-code-mods.md) · Map: [Doubt Stack v2](../map.md) · Earlier note: [claude-code-mods.md](claude-code-mods.md)
Researched: 2026-11-05

## Sources

- **Docs** (code.claude.com, fetched 2026-11-05 as `.md`). The reference page still says it covers "the Claude Code CLI and the Desktop app as of v2.1.290, and the VS Code extension as of v2.1.299", though it now carries notes up to v2.1.307.
  - [Mods overview](https://code.claude.com/docs/en/plugins/mods/overview), [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference), [Draw in the interface](https://code.claude.com/docs/en/plugins/mods/interface), [Use the mods API](https://code.claude.com/docs/en/plugins/mods/api), [Create a mod](https://code.claude.com/docs/en/plugins/mods/create), [Troubleshoot](https://code.claude.com/docs/en/plugins/mods/troubleshoot), [Admin](https://code.claude.com/docs/en/plugins/mods/admin)
  - [Remote Control](https://code.claude.com/docs/en/remote-control), [Cloud environments](https://code.claude.com/docs/en/cloud-environments), [Fullscreen rendering](https://code.claude.com/docs/en/fullscreen), [Settings reference](https://code.claude.com/docs/en/settings-reference), [Publish a plugin](https://code.claude.com/docs/en/plugins/publish), [Plugin loading](https://code.claude.com/docs/en/plugins/loading)
- **claude.com docs:** [Plugin platform support](https://claude.com/docs/plugins/platform-support) and [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist).
- **Announcement:** [Customize Claude Code with mods in TypeScript](https://claude.com/resources/articles/claude-code-mods) (claude.com, dated October 1, 2026).
- **Source:** `anthropics/claude-code` at HEAD [`26382c0`](https://github.com/anthropics/claude-code/tree/26382c08758260c9f5deb2019d8fe851f89fa9ae) (2026-11-04), diffed against [`03b5892`](https://github.com/anthropics/claude-code/tree/03b5892ee77de289bcd5dfa39f541525ade74aff/mods) (2026-10-15).
  - Below, "CHANGELOG L*n*" links to [`CHANGELOG.md` at 26382c0](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1).
  - The CHANGELOG at 03b5892 ended at 2.1.301. Versions 2.1.302 to 2.1.318 shipped after the earlier note (2.1.302 on 2026-10-16, 2.1.318 on 2026-11-04).
- **Current CLI:** **2.1.318**. This is the top of the CHANGELOG, the newest `v2.1.318` git tag, and npm `@anthropic-ai/claude-code@latest`.
- **Not done.** Claude Code isn't installed here, so I couldn't run `/plugin-types` for a current d.ts or try anything live. The GitHub releases API was refused in this session (HTTP 403), so I used git tags and npm for the version.

**About the categories below.** The earlier note didn't use the CHANGELOG. Some entries that answer its open questions were already in the CHANGELOG on 2026-10-16 (2.1.288 to 2.1.301). They are listed under **Newly answered**, not **Changed**, and each gives its version.

## Short answer

No. Nothing changes the conclusion: a mod is still a **desktop/terminal tool**, and it has **no tap-to-anchor on text**.

- **Anchoring.** It moves one step closer than "nothing".
  - The CHANGELOG documents `$.ui.selection()` (2.1.288). It returns the text the user last selected **in fullscreen mode**, plus the transcript row when the selection sits in one row.
  - That makes a **select-then-act** flow plausible in the terminal: drag-select a sentence in Claude's reply, then press a mod button or run a command that reads the selection.
  - It is not tap-to-anchor. It returns no character offsets, it covers the terminal's fullscreen renderer only, which is a research preview, and the docs still don't document it.
  - `Text` and `Markdown` still raise no press events.
- **Mobile.** The docs' "where mods run" table is unchanged: mod drawings show "in the terminal on your machine" over Remote Control, and not at all in cloud sessions.
  - Two primary sources hint at some mobile rendering: a 2.1.301 CHANGELOG line about mod trees above the question dialog "in VS Code and the desktop and mobile apps", and a 2026-11-02 comment in the built-in `diff` mod.
  - No docs page confirms it, and neither points to a general reading view on the phone.

## Findings

### 1. Anchoring: selection, hit-testing, press events

**Newly answered (previously unverified).**
- **What `$.ui.selection` returns.** "Added `$.ui.selection()` for mods: returns the text you last selected in fullscreen mode and, when the selection lies within one transcript row, that row" (2.1.288, [CHANGELOG L1808](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1808)).
- **Fullscreen selection.** The [fullscreen](https://code.claude.com/docs/en/fullscreen) page describes in-app click-and-drag selection, where a double-click takes a word and a triple-click takes a line.
  - It also says most keys, plain arrows and typed characters among them, clear the selection.
  - Fullscreen is a "research preview", and whether it is on by default "depends on your setup".
- **Inference (untested): a select-then-ask flow.**
  - The user selects a sentence in a Claude reply in fullscreen.
  - The user then presses a "Doubt" `Button` (in a pane, the band, or a rewritten `AssistantMessage`) or types `/doubt`.
  - The mod reads `$.ui.selection()` and finds the sentence's position in the stored message by text search. That matches v1's `selection` anchor and its fallback to searching for `quote`.
- **Unknowns in that flow.**
  - The shape of the returned "row" is unknown: no published types, and no docs.
  - "Last selected" suggests the text survives once the highlight clears, but that is unverified.
  - It is also unverified whether typing `/doubt`, which clears the highlight, still leaves the text readable.
  - There is no source for the Desktop app or VS Code.

**Unchanged (rechecked).**
- **Press events.** Only `Button`, `Input` and `Select` raise `ui.press`, `ui.input` or `ui.select`. `Markdown` keeps `onLinkPress` and `pressableLinks`, and `Text` gets no press event ([reference: interface events, elements](https://code.claude.com/docs/en/plugins/mods/reference#interface)).
- **Selection in the docs.** `selection` is still only a name in the `$.ui` method list ([reference: mods API methods](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)). No other mods page mentions it: I searched every `plugins/mods/*` page fetched.
- **Types.** `mods/types/claude-code.d.ts` and `mods/README.md` are byte-identical between 03b5892 and 26382c0. The d.ts is still "Written by Claude Code 2.1.277", last changed in `bf2323b` (2026-10-13), and has no `selection` method. The docs tell authors to trust the generated per-build types over any page ([create: get the types for your build](https://code.claude.com/docs/en/plugins/mods/create#get-the-types-for-your-build)).
- **The earlier workarounds still stand:** a link per sentence, a "?" button per block, and a `Client` region with pointer events in cell coordinates.

**Changed (after 2026-10-16).**
- A click on a mod button was sometimes lost when buttons with the same label and no `key` were redrawn unchanged. 2.1.304 fixes this ([CHANGELOG L719](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L719)). It matters for a "?" button on every block: give each one a `key`.

### 2. Mobile, Remote Control, cloud

**Unchanged (rechecked).**
- The [overview "where mods run" table](https://code.claude.com/docs/en/plugins/mods/overview#where-mods-run) is the same as before:
  - Remote Control from claude.ai or the mobile app: hooks run "in the session on your machine", and the drawing shows "In the terminal on your machine".
  - Cloud sessions: hooks run "for a plugin that reaches the cloud session", and the drawing shows "No".
- The render-site and element tables still list only Terminal, Desktop and VS Code ([reference](https://code.claude.com/docs/en/plugins/mods/reference#render-sites)).
- The October 1 announcement says mods "work in the Claude Code CLI and desktop app" and "can target the terminal, the desktop app, or both" ([article](https://claude.com/resources/articles/claude-code-mods)).
- **Cloud.** User-scoped `enabledPlugins` and plugins a repo declares still don't carry over ([cloud environments](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)).
- **Remote Control.** The page still says "commands that only run in the terminal interface ... work only from the local CLI", and lists the built-in commands that work from mobile. It says nothing about commands a mod or plugin registers ([Remote Control](https://code.claude.com/docs/en/remote-control)).
- **The d.ts `mobile` table** is unchanged: `Box`, `Text`, `Button`, `Svg`, `Link`, `Code` and `Markdown`, with a comment that `Input`/`Select` are missing because of the control protocol ([d.ts L3152–3165 at 26382c0](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/mods/types/claude-code.d.ts#L3152)).

**Newly answered / new signals (conflicting with the docs).**
- **2.1.301 (already out on 2026-10-16):** "Improved mods: in VS Code and the desktop and mobile apps, a tree drawn above the question dialog can now hold Markdown and up to 48 rows; the terminal keeps 12 plain rows" ([CHANGELOG L897](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L897)).
  - This is the first primary source that names the mobile apps as drawing a mod tree, at the `AskUserQuestion` site.
  - It contradicts the docs' render-site table, which lists `AskUserQuestion` for Terminal, Desktop and VS Code only.
- **Changed, 2026-11-02:** the built-in `diff` mod's comments now say the mobile app carries `Select` like the terminal and desktop.
  - `is-on-pane-surface.ts` went from "the mobile app, which has no Select and is not terminal-wide" to "the mobile app, which is not terminal-wide".
  - `kit/ui/ui.ts` now says "The terminal and the desktop carry all five [Box, Text, Button, Select, Code], as the mobile app does" (commit [`f0b737f`](https://github.com/anthropics/claude-code/commit/f0b737f94f3b09bafd851ce47414f9877e06922e); [ui.ts at 26382c0](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/mods/diff/hooks/views/kit/ui/ui.ts)).
  - **Inference:** a newer build than the published 2.1.277 d.ts has grown the `mobile` element table. The `diff` mod still never draws its pane on `mobile`.
- **Changed, 2.1.317:** "Fixed Remote Control and SDK hosts offering 'don't ask again' on a mod's tool calls" ([CHANGELOG L107](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L107)). **Inference:** permission prompts raised by a mod's tool calls reach Remote Control clients, the phone included, as prompts. That is not UI the mod draws.

**Net.** Some mobile rendering exists or is coming. Nothing says a mod `Pane` or a rewritten `AssistantMessage` draws on the phone, and the docs still say no.

### 3. Stability, breaking changes, versions

**Unchanged (rechecked).**
- **Early-access labels:** the repo README and the d.ts header still say "Early access", because both files are unchanged.
- **The docs:** "Mods are on by default" from CLI v2.1.287 (Desktop v2.1.286) ([overview](https://code.claude.com/docs/en/plugins/mods/overview#turn-mods-on-or-off)). The create page says "The events and methods can change between releases" ([create](https://code.claude.com/docs/en/plugins/mods/create#get-the-types-for-your-build)).
- **Kill switch:** the rollout switch that lets Anthropic turn mods off remotely is still documented ([troubleshoot](https://code.claude.com/docs/en/plugins/mods/troubleshoot#check-whether-mods-can-load)).

**Changed (2.1.302–2.1.318): behaviour changes that affect this app.** I found no removals or renames of `$` methods or elements.
- **Prompts from a mod (2.1.318).** "Changed what a mod attaches at `prompt.submit` to stay in the user's turn rather than go out as a system message" ([L64](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L64)).
- **After an interruption (2.1.304).** Once the user stops a turn, calls that start new work are refused with `the session was stopped and nobody has sent input since` until the user's next input. `$.prompt.submit` and `$.command.run` behaved this way before 2.1.304 ([api: calls after the user interrupts](https://code.claude.com/docs/en/plugins/mods/api#calls-and-background-work-after-the-user-interrupts-a-turn)). A doubt tutor can't restart itself after the user presses Stop.
- **Pane width (2.1.305).** A docked pane is capped at 45% of the terminal's width, including a width kept from a wider terminal ([L690](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L690); [interface](https://code.claude.com/docs/en/plugins/mods/interface#open-a-pane-at-the-right-time)). A side-pane reading view is therefore narrow. The transcript (rewriting `AssistantMessage`) is the roomier place to read.
- **`settings.read` (2.1.304).** Hooks now receive each settings layer, so a managed mod can cap `cleanupPeriodDays` ([L760](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L760)). See §4.
- **VS Code (2.1.304).** VS Code now draws mods in sessions on Bedrock, Vertex AI or Foundry, behind an LLM gateway, or with telemetry off ([L770](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L770); [overview table](https://code.claude.com/docs/en/plugins/mods/overview#where-mods-run): "needs 2.1.304 or later"). The earlier note's caveat that VS Code draws only "in sessions that fetch feature flags" no longer holds from 2.1.304.

**Newly answered: changes before 2026-10-16 that the earlier note didn't list.**
- **2.1.299: `bold` deprecated.** `bold` on `Text` is deprecated in favour of `weight`. `Text` gains `size`, `weight`, `mono` and `tabular`, and `Box` gains named spacing steps. A tree that uses these doesn't draw at all on earlier releases ([L1005](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1005); [reference: Text typography](https://code.claude.com/docs/en/plugins/mods/reference#text-typography-props)).
- **2.1.299: `turn.start`.** The hook now also fires for subagents' and teammates' turns ([L1168](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1168)). A mod that spawns doubt agents must check `e.agentId`.
- **2.1.299: `claude plugin test`.** Render trees now carry `part: { plugin }`, so exact-tree assertions must include it ([L1154](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1154)).

**Version.** The current CLI is 2.1.318 (see Sources). The docs still label themselves "as of v2.1.290" (CLI/Desktop) and "v2.1.299" (VS Code), and the public d.ts is still 2.1.277, so the skew noted before has grown.

### 4. `$.store`, and streaming from model calls

**Unchanged (rechecked).**
- **Size:** 4 MiB of JSON in total ([reference: limits](https://code.claude.com/docs/en/plugins/mods/reference#limits)).
- **Location and sharing:** a per-plugin JSON file under `~/.claude/plugins/store/`, shared by every session on the machine ([reference](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)).
- **Expiry:** deleted when "no session reads or writes the store for `cleanupPeriodDays`" ([interface: keep state](https://code.claude.com/docs/en/plugins/mods/interface#keep-state)), which defaults to **30** ([settings](https://code.claude.com/docs/en/settings-reference#cleanupperioddays)). The settings page now adds that `0` fails validation, and suggests a large value such as `3650` for long retention.
- **Sync:** still no mention of syncing anywhere.
- **Changed (2.1.304):** an organization's managed mod can now cap `cleanupPeriodDays` ([L760](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L760)). This matters only on a managed machine.

**Streaming: unchanged.**
- No source says `$.model.complete` or `$.model.fork` streams. The API page still documents a single result (`r.isAnswered`, `r.text`) ([api: send one prompt](https://code.claude.com/docs/en/plugins/mods/api#send-one-prompt)).
- No CHANGELOG entry from 2.1.278 to 2.1.318 adds streaming to them.

**Model calls: changed, and newly answered.**
- **Changed (2.1.318):** `$.model.fork` takes an `effort` option, so a side job can run at `low` effort, and the result reports the effort sent ([L7](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L7)). This suits a cheap doubt answer from a fork.
- **Newly answered (2.1.292):** `$.model.complete` supports prompt caching. `prompt` and `system` take text blocks, and `cache: true` on a block caches up to it ([L1489](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1489)). That suits v1-style curated doubt context that repeats the same lesson prefix.

### 5. Web search, `$.prompt.submit`, `$.agent.spawn`

**Unchanged (rechecked).**
- `$.prompt.submit({ text })` still waits for an idle session and starts a real turn, and `asUser: true` sends the text as the user's own words ([api: start a turn](https://code.claude.com/docs/en/plugins/mods/api#start-a-turn-from-a-background-job)).
- `$.tool` still has `register`, `call`, `check` and `list`, and `$.agent` still has `register`, `spawn` and `list` ([reference](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)).

**Changed.**
- **2.1.318:** what a mod attaches at `prompt.submit` stays in the user's turn (§3).
- **2.1.304:** submitted prompts and spawned work are refused after an interruption until the user's next input (§3).

**Newly answered (before 2026-10-16, not in the earlier note).**
- **2.1.290: WebSearch budget.** The interactive session's WebSearch budget refills at 100 calls an hour (`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR`) instead of ending after 200 calls ([L1742](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1742)). **Inference:** WebSearch calls a mod makes through `$.tool.call` count against the same budget. No source says so.
- **2.1.300: `$.ui.view({ agentId })`** shows an agent's transcript in the main view, and `$.ui.view({})` goes back ([L911](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L911)). A doubt answered by a subagent could be opened full-view this way. It is not in the docs' method table.

**Still unverified.** I found no source on whether `$.tool.call({ tool: 'WebSearch' })` works from a mod in practice, or on which plans and providers.

### 6. Distribution and billing

**Newly answered: does Anthropic's directory accept mods?** Yes.
- "The directory lists a mod, which is code a plugin names under `modules` in `hooks/hooks.json`, for Claude Code" ([platform support](https://claude.com/docs/plugins/platform-support#compare-component-support-by-app)).
- The pre-submission checklist requires `hooks/hooks.json` to hold "a top-level `hooks` object, a `modules` array for a mod, or both" ([checklist: hooks, skills, commands, and agents](https://claude.com/docs/plugins/pre-submission-checklist#hooks-skills-commands-and-agents)).
- Listings still go through a security scan and the Anthropic Software Directory Policy (same page).
- Hooks are "Ignored" in claude.ai Chat, and Chat includes the mobile apps. So a directory-listed mod runs only in Claude Code, and in Cowork if Cowork loads modules. The page says hooks "Load" in Cowork but names mods for Claude Code only, so mods in Cowork are unverified.

**Changed: the submission process.**
- The [publish page](https://code.claude.com/docs/en/plugins/publish#submit-to-anthropics-directory) now describes a developer portal at claude.ai/directory/manage. It still requires a paid claude.ai plan.
- A directory install reaches Claude Code as `<name>@synced` through account sync, in terminal sessions signed in with a claude.ai account ([loading: synced plugins](https://code.claude.com/docs/en/plugins/loading)).
- `claude-plugins-official` takes no submissions through the portal.
- The publish page also lists `--plugin-url` pointed at a release `.zip` as a way to share without a marketplace.
- 2.1.317: the built-in `plugin-authoring` skill offers, once a mod works, to help share it ([L158](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L158)).

**Billing: unchanged.** `$.model.complete` and `$.model.fork` "use the session's credentials, so they bill to the user's plan, API key, or cloud provider" ([api: call a model](https://code.claude.com/docs/en/plugins/mods/api#call-a-model)). I found no billing changes.

### 7. Other mod changes that matter for a reading or tutoring app

These are all newly answered: they shipped before 2026-10-16 but weren't in the earlier note.
- **Typography:** `Text` `size` (`caption` to `title`), `weight`, `mono` and `tabular` (2.1.299). The terminal and VS Code ignore `size`, `mono` and `tabular`, so they help only in the Desktop app ([reference](https://code.claude.com/docs/en/plugins/mods/reference#text-typography-props)).
- **Right-to-left text:** a `dir` prop on `Text` (2.1.300, [L912](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L912)).
- **Multi-line `Input`:** a `rows` prop for a text field of several lines in the terminal, where Enter submits and Shift+Enter starts a new line (2.1.301, [L858](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L858)). It fits typing a longer doubt. VS Code ignores `rows`.
- **Rich `Button`:** a `Button` can hold `Text` children, so a list row is one pressable (2.1.295, [L1287](https://github.com/anthropics/claude-code/blob/26382c08758260c9f5deb2019d8fe851f89fa9ae/CHANGELOG.md?plain=1#L1287)). The Desktop app and VS Code draw only the `label`.
- **Limits (unchanged):** 100,000 characters of text drawn per tree, 20,000 elements, and nesting 32 deep ([reference: limits](https://code.claude.com/docs/en/plugins/mods/reference#limits)).

## Open / unverified

- **`$.ui.selection()`:**
  - The exact return shape, including what "that row" contains and whether it carries a message id.
  - Whether it works in the Desktop app or VS Code, or only in the terminal's fullscreen renderer.
  - Whether the text survives after the highlight clears, for example after typing a slash command.
  - Nothing in the public d.ts or the docs answers these. Running `/plugin-types` on 2.1.318 would.
- **Mobile drawing:** what the mobile app draws today.
  - Two sources point to some mobile rendering: the 2.1.301 CHANGELOG line about the question dialog, and the `diff` mod's comment that `mobile` now carries `Select`.
  - The docs still say Remote Control shows mod drawings only on the computer.
  - No source says `Pane` or `AssistantMessage` rewrites draw on the phone.
- **Mod slash commands from mobile:** still not addressed by the Remote Control page.
- **WebSearch through `$.tool.call`:** still not seen working. It is also unknown whether it shares the 100-calls-an-hour budget.
- **Mods in Cowork:** whether directory-listed mods run there.
- **Live testing:** none was done. Claude Code isn't installed here.
