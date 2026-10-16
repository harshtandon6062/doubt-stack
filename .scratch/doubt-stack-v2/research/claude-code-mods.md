# Research: What can Claude Code mods do, and on which devices?

Ticket: [01-claude-code-mods](../issues/01-claude-code-mods.md) · Map: [Doubt Stack v2](../map.md)
Researched: 2026-10-16

## Sources

- **Docs** (code.claude.com, which describe the CLI and Desktop "as of v2.1.290" and VS Code "as of v2.1.299"):
  - [Mods overview](https://code.claude.com/docs/en/plugins/mods/overview)
  - [Mods reference](https://code.claude.com/docs/en/plugins/mods/reference)
  - [Draw in the interface](https://code.claude.com/docs/en/plugins/mods/interface)
  - [Use the mods API](https://code.claude.com/docs/en/plugins/mods/api)
  - [Troubleshoot](https://code.claude.com/docs/en/plugins/mods/troubleshoot)
  - [Admin](https://code.claude.com/docs/en/plugins/mods/admin)
  - [Remote Control](https://code.claude.com/docs/en/remote-control)
  - [Cloud environments](https://code.claude.com/docs/en/cloud-environments)
  - [Publish a plugin](https://code.claude.com/docs/en/plugins/publish)
  - [Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)
  - [Settings reference](https://code.claude.com/docs/en/settings-reference)
- **Source:** `anthropics/claude-code` at commit [`03b5892`](https://github.com/anthropics/claude-code/tree/03b5892ee77de289bcd5dfa39f541525ade74aff/mods) (2026-10-15). It contains [`mods/README.md`](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/README.md), the four built-in mods, and [`mods/types/claude-code.d.ts`](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts). Below I call that file "the d.ts". Its first line says it was written by Claude Code **2.1.277**.
- **Version skew.** The d.ts on GitHub is older than the docs. The reference page says so: "The copy on GitHub can be older than the Claude Code version you have installed" ([reference](https://code.claude.com/docs/en/plugins/mods/reference)). Where the two disagree, this note follows the docs and flags the conflict. Claude Code is not installed on this machine, so I could not run `/plugin-types` to get the current d.ts or try anything live.

## Short answer

You could build Doubt Stack as a mod, but only as a **desktop or terminal tool**. Nothing a mod draws reaches the phone today. Long rendered markdown is available. **Tapping a sentence** is not: there is no hit-testing on text, so tap-to-anchor needs a workaround. Several workarounds look plausible on paper, and none of them is verified. In exchange, a mod gets things an artifact can't have: real Claude Code turns with tools such as WebSearch, subagents, file access, and usage billed to the user's own plan.

## Findings

### 1. A long rendered-markdown reading view, and tapping a sentence to anchor a doubt

**What exists.**
- **`Markdown` element.** It draws "text formatted the way Claude's replies are" and is available on the terminal, Desktop and VS Code ([interface](https://code.claude.com/docs/en/plugins/mods/interface#build-a-tree-from-elements), [reference elements table](https://code.claude.com/docs/en/plugins/mods/reference#elements)).
  - Each `Markdown` holds at most 10,000 characters ([d.ts L4835](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L4835)).
  - One tree draws its first 100,000 characters ([reference limits](https://code.claude.com/docs/en/plugins/mods/reference#limits)).
  - So a long Lesson has to be split across several `Markdown` blocks, and anything past 100k characters in one drawing is cut.
- **Where a reading view can live.**
  - **A Pane:** a sidebar beside the transcript in a wide fullscreen terminal, otherwise a framed region above the prompt ([interface](https://code.claude.com/docs/en/plugins/mods/interface#pick-where-to-draw)). The reference says "a tree taller than the pane scrolls as a whole". The pane's scroll window is owned by the engine, and the person moves it with the keys while the pane has focus ([reference render sites](https://code.claude.com/docs/en/plugins/mods/reference#render-sites); `Pane.scroll` at [d.ts L8367](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L8367)). The built-in `diff` mod handles `ui.scroll` itself so the wheel moves its content under a pinned header ([diff README](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/diff/README.md)), so mod-controlled scrolling works.
  - **The transcript itself.** `AssistantMessage` is a render site on the terminal, Desktop and VS Code. A hook can "replace the drawing" with its own tree, and the rewrite changes only the drawing, not the stored message ([interface: change what Claude Code already draws](https://code.claude.com/docs/en/plugins/mods/interface#change-what-claude-code-already-draws); [d.ts L7942–7966](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L7942)).
- **Controls.** Every surface has `Button`, `Box` (flex, borders, hover reveal) and `Link`. `Input` and `Select` work on the terminal, Desktop and VS Code ([reference elements](https://code.claude.com/docs/en/plugins/mods/reference#elements)).

**What does not exist: hit-testing on text.**
- `Text` and `Markdown` raise no press events. The only presses are `Button`, `Input`, `Select`, and links inside a `Markdown` that has `onLinkPress` ([reference: interface events](https://code.claude.com/docs/en/plugins/mods/reference#interface); [d.ts `MarkdownProps` L4826–4862](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L4826)).
- In the d.ts I read, nothing reports which character or sentence was clicked. The docs' method table lists a `$.ui.selection` method ([reference: mods API methods](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)). It is not in the GitHub d.ts and no guide documents it. **Unverified:** what it returns, and whether it gives a text selection in the transcript or a pane.

**The closest it gets.** These are my inferences from the API. None was tested.
- **(a) Turn sentences into links.** Before drawing a paragraph, rewrite each sentence as `[sentence](https://x.invalid/s/N)` and draw it with `Markdown` + `onLinkPress` + `pressableLinks`. A click on a link raises `ui.press` naming the link and opens nothing ([d.ts L4846–4861](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L4846)). This is the nearest thing to "tap a sentence" on every drawing surface. The cost is that every sentence would look like a link, and there is no hover styling for links.
- **(b) A "?" button on each block.** Under each paragraph of a rewritten `AssistantMessage`, or in a Pane, draw a `Button` that opens a doubt on that whole block, and draw doubt cards as `Box`/`Markdown` under the block. This matches v1's "slot under the paragraph" layout, but anchors whole blocks rather than sentences.
- **(c) A `Client` region.** A second module, available on the terminal and Desktop only, gets raw pointer events in **cell coordinates** (`onPointer`, [d.ts L1150–1191, L1290](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L1150)). Because it lays out its own `Text`, it could map (x, y) to a sentence. But it would have to wrap the text itself, so it couldn't use `Markdown`'s layout, and it gets no mods API ([interface elements table](https://code.claude.com/docs/en/plugins/mods/interface#build-a-tree-from-elements)). It is the most precise option and the most work.

**Streaming.**
- `$.model.complete` returns the reply "whole, not streamed" ([d.ts L5128](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L5128)). A doubt answered that way appears all at once.
- Main-line answers that run as real Claude Code turns stream in the transcript as usual.

### 2. Which surfaces run mods, and what works on mobile

The docs' table ([overview: where mods run](https://code.claude.com/docs/en/plugins/mods/overview#where-mods-run)):

| Where | Hooks run | Drawing shows |
|---|---|---|
| `claude` in a terminal, including JetBrains and IDE terminals | Yes | Yes |
| Desktop app, Code tab (not WSL) | Yes | Yes, except terminal-only elements (`Raster`, `Image`) |
| VS Code extension chat panel | Yes | Yes, from extension 2.1.299, in sessions that fetch feature flags |
| `claude -p` / Agent SDK | Yes | No |
| **Remote Control from claude.ai or the mobile app** | Yes, on your machine | **Only in the terminal on your machine** |
| **Cloud session** (Claude Code on the web) | Yes, if the plugin reaches the session | **No** |

- **On mobile, nothing a mod draws appears today.** The d.ts does define a `mobile` surface with `Box`, `Text`, `Button`, `Svg`, `Link`, `Code` and `Markdown`, and no `Input`, `Select` or `Client` ([d.ts L3152–3165](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L3152)). Its comment says the missing `Input` is "not a limit of the device" but of the control protocol. That suggests mobile drawing is planned. But the docs' render-site and element tables list only Terminal, Desktop and VS Code ([reference](https://code.claude.com/docs/en/plugins/mods/reference#render-sites)). The built-in `diff` mod also skips panes on `mobile`, because it "has no Select and is not terminal-wide" ([diff `is-on-pane-surface`](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/diff/hooks/is-on-pane-surface/is-on-pane-surface.ts)).
- **What a phone gets.** Through Remote Control the phone is "a window into" the local session, and the computer has to stay on ([Remote Control](https://code.claude.com/docs/en/remote-control)). So a phone would see the plain conversation, meaning the Main line as normal Claude replies, with no doubt UI. **Unverified:** whether a slash command a mod registers can be run from the mobile app. The Remote Control page lists which built-in commands work from mobile and says terminal-UI commands are local-only.
- **Plugins in cloud sessions.** User-scoped plugins and repo-declared `enabledPlugins` do not carry over into cloud sessions ([cloud environments: what carries over](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)).
- **Desktop and VS Code differences.** The `AbovePrompt` band works on the terminal and Desktop. The older GitHub d.ts says terminal only ([d.ts L8312](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L8312)), which is an example of the skew. VS Code ignores button hotkeys and `Box` hover, and frames mod drawings with a "From the … plugin" label ([interface: VS Code](https://code.claude.com/docs/en/plugins/mods/interface#draw-in-the-vs-code-extension)).

### 3. `$.store`: size, location, sync

- **Size:** 4 MiB of JSON for the whole store ([reference limits](https://code.claude.com/docs/en/plugins/mods/reference#limits); [d.ts L2885](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L2885)).
- **Location:** "a JSON file of your plugin's own under `~/.claude/plugins/store/`" ([interface: keep state](https://code.claude.com/docs/en/plugins/mods/interface#keep-state)).
- **Sharing:** every session *on the machine* shares it. `get` followed by `set` is not atomic, so put each item under its own key ([interface: save from more than one session](https://code.claude.com/docs/en/plugins/mods/interface#save-from-more-than-one-session)).
- **Expiry:** values last until the mod deletes them, "or no session reads or writes the store for `cleanupPeriodDays`" ([interface: keep state](https://code.claude.com/docs/en/plugins/mods/interface#keep-state)). `cleanupPeriodDays` defaults to **30** ([settings reference](https://code.claude.com/docs/en/settings-reference#cleanupperioddays)). A study archive left unused for a month could be deleted unless Harsh raises that setting.
- **Sync:** no source mentions syncing `$.store` across devices. It is a local file, so I conclude it does not sync. That is an inference from the docs saying nothing, not a stated fact.
- **Alternatives:**
  - `$.fs.write` can put Lessons anywhere the user can write, such as a git repo or a synced folder of markdown files, at up to 4 MiB per file. Writes are not atomic ([reference: mods API methods](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods), [limits](https://code.claude.com/docs/en/plugins/mods/reference#limits)).
  - `$.http.fetch` can reach any backend ([api: reach files, processes, network](https://code.claude.com/docs/en/plugins/mods/api#reach-files-processes-and-the-network)).
  - `$.state` lasts only for the session ([interface: keep state](https://code.claude.com/docs/en/plugins/mods/interface#keep-state)).

### 4. Web search, and full Claude Code turns with tools

The model calls themselves have no tools:
- `$.model.complete` sends one user message with your `system` and no tools.
- `$.model.fork` resends the session's conversation and system prompt. It includes Claude's tools, but the model can't call them, and it shares the prompt cache.

([api: call a model](https://code.claude.com/docs/en/plugins/mods/api#call-a-model)). The surrounding API covers both needs.

- **Start a full turn.** `$.prompt.submit({ text })` starts a real turn in the session, with all its tools, once the session is idle. `asUser: true` sends the text as the user's own words ([api: start a turn from a background job](https://code.claude.com/docs/en/plugins/mods/api#start-a-turn-from-a-background-job); [reference: `$.prompt`](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)). This is the natural way to run the Main line: the Lesson *is* the Claude Code conversation, and Claude can use WebSearch on its own.
- **Spawn a subagent.**
  - `$.agent.spawn({ prompt, subagentType, model })` starts a background subagent. Its answer arrives on `turn.complete`, matched by `agentId` ([d.ts L2697–2741, L313–323](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L2697)).
  - `$.agent.register` defines an agent type with its own system prompt and a `tools` list ([d.ts L2715–2740](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L2715)).
  - Together these could give a "doubt tutor" agent with `WebSearch`/`WebFetch` and keep doubts out of the main transcript.
- **Call the WebSearch tool directly.**
  - `$.tool.call({ tool, ... })` runs any tool the session has, through permission checks ([d.ts L2582–2593](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L2582)).
  - The d.ts types `WebSearch` input as `{ query, allowed_domains?, blocked_domains? }`, and its result as hits with `title` and `url` ([d.ts L12820, L13366](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L13366)).
  - A mod could therefore search, then pass the results to `$.model.complete` with citations.
  - **Unverified:** I have not seen it run. WebSearch availability also depends on provider and plan, which I did not check.
- **Other routes.** `$.mcp.call` reaches any MCP server the session has connected, and `$.http.fetch` can call any HTTP API ([reference: mods API methods](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)).

### 5. API stability and sharing

**Stability.** The sources conflict.
- The repo README still says "Early access … the API … may change between releases without notice", and the d.ts header says the same ([README](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/README.md); [d.ts L4](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L4)).
- The docs now say "Mods are on by default" from v2.1.287 (Desktop v2.1.286), and that the early-access `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` variable is ignored ([overview: turn mods on or off](https://code.claude.com/docs/en/plugins/mods/overview#turn-mods-on-or-off)).
- The API has visibly drifted:
  - `$.model.complete` returns a string in the 2.1.277 d.ts ([L2246](https://github.com/anthropics/claude-code/blob/03b5892ee77de289bcd5dfa39f541525ade74aff/mods/types/claude-code.d.ts#L2246)), but `{ isAnswered, text, reason, usage }` in the docs ([api: send one prompt](https://code.claude.com/docs/en/plugins/mods/api#send-one-prompt)).
  - Many reference entries carry "requires v2.1.29x" notes.
- Anthropic can turn installed mods off remotely with a "rollout switch" ([troubleshoot: check whether mods can load](https://code.claude.com/docs/en/plugins/mods/troubleshoot#check-whether-mods-can-load)).
- Organizations can block user mods with `allowManagedModsOnly`, `allowManagedHooksOnly` or `disableAllHooks` ([reference: settings](https://code.claude.com/docs/en/plugins/mods/reference#settings-and-environment-variables)).
- Treat the API as moving: pin to a version and expect breakage.

**Sharing.** Yes. A mod *is* a plugin and installs like one: `/plugin install name@marketplace` ([overview: install or update a mod](https://code.claude.com/docs/en/plugins/mods/overview#install-or-update-a-mod)). There are three ways to distribute ([publish](https://code.claude.com/docs/en/plugins/publish#choose-how-to-distribute)):
- **Send the folder or a .zip.** The recipient loads it with `--plugin-dir`, or moves it under `~/.claude/skills/`.
- **Your own marketplace.** A git repo with `.claude-plugin/marketplace.json`, added with `claude plugin marketplace add owner/repo` ([create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)).
- **Anthropic's directory.** You submit it from a paid claude.ai plan.

Unverified: whether the directory accepts plugins that contain mods. The repo README notes that the built-in mods "are not listed in this repository's marketplace". Recipients see the overview's trust warnings: a mod runs unsandboxed with the user's permissions ([overview: decide whether to trust a mod](https://code.claude.com/docs/en/plugins/mods/overview#decide-whether-to-trust-a-mod)).

### 6. Billing for model calls

- `$.model.complete` and `$.model.fork` "use the session's credentials, so they bill to the user's plan, API key, or cloud provider" ([api: call a model](https://code.claude.com/docs/en/plugins/mods/api#call-a-model)).
- The trust list says a mod can "spend your usage: call a model on your plan or API key" ([overview](https://code.claude.com/docs/en/plugins/mods/overview#what-a-mod-can-reach)).
- Turns started with `$.prompt.submit` and agents started with `$.agent.spawn` are ordinary Claude Code turns and subagents. I infer they bill the same way as any other turn; no source states this separately.
- `$.model.fork` reports its token `usage`, and `$.session.usage()` exposes plan rate-limit windows ([reference: `$.session`](https://code.claude.com/docs/en/plugins/mods/reference#mods-api-methods)). A mod could therefore show Harsh how much of his plan a Lesson used.

## What it would be like to use (synthesis)

- **Where it runs.** Harsh starts `claude` (or Desktop's Code tab) in a study folder and runs `/lesson <topic>`. The Main line is the Claude Code conversation itself, so it streams and can search the web. Doubts open as cards under paragraphs in the transcript or in a docked pane. The doubt tutor would be a fork (cheap, cached, sees the whole Lesson), a `complete` call (v1-style curated context), or a WebSearch-capable subagent.
- **Look.** It is a terminal or desktop app look: monospace cells, Ink-style boxes, no custom fonts or CSS.
- **Anchoring** is the weakest part. It means a link-per-sentence or a button-per-block, unless a `Client` region does its own text layout.
- **Storage** is a 4 MiB local JSON store that can expire, or files on disk, so cross-device use comes from git or a sync folder rather than from the platform.
- **On a phone** it is the bare conversation over Remote Control, with the computer left on.

## Open / unverified

- **`$.ui.selection`:** what it returns, and whether it gives a text selection that could anchor a doubt. It is listed in the docs and documented nowhere I could find.
- **Mobile drawing:** whether it is coming. The d.ts defines the `mobile` table, but the docs say nothing a mod draws appears on mobile.
- **WebSearch:** whether `$.tool.call({ tool: 'WebSearch' })` works from a mod in practice, and on which plans and providers.
- **Mobile commands:** whether mod-registered slash commands run from the mobile app over Remote Control.
- **Anthropic's directory:** whether it accepts mod plugins.
- **Live testing:** nothing above was run. Claude Code isn't installed here, so every behaviour comes from docs and types alone.
