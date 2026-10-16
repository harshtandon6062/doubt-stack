# Research: the artifact on a weak phone, and what's new since contract 0.2.67

Ticket: [02-artifact-on-phone](../issues/02-artifact-on-phone.md) · Map: [Doubt Stack v2](../map.md)
Researched: 2026-10-16

## Short answer

- **Reloads are expected, not a bug in the page.** Chrome on Android leaves memory management to the OS, and the OS kills background renderer processes first. A killed or discarded tab reloads when you return, with no event first. The platform also reloads every open view when a new version of the artifact is published. v1 then shows the start page because it never reads back the `ds.last` key it writes.
- **The fix is the page's job.** Save "where I am" in `localStorage` (synchronous) whenever it changes and on `visibilitychange → hidden`. Keep the durable copy in `db`. Restore both on load.
- **No memory budget is documented** for an artifact page. The only page size cap is 16 MB. On a phone with less than 2 GB of RAM, the artifact frame most likely shares one renderer process with claude.ai. v1 builds DOM for every doubt in the Lesson, folded ones included, so a long Lesson goes well past Lighthouse's 1,400-element "excessive" line.
- **Since 0.2.67:** the live artifact is still pinned to 0.2.67. Using anything newer means republishing with `contract: "latest"`. Contract 0.2.82 has `sample` `tools`, `images`, `model`, `effort`, `sample.json`, `sample.limits`, `delta` and a configurable cache. It also has `mcp`, `db` access rules with a stated 25,000-document cap, and `room.sendToClaudeSession`. **`sample` still has no server-side session or history.**
- **Sharing:** each viewer pays for `sample` from their own Claude plan. Their data goes into *this artifact's* database (counting toward its caps) and is private even from Harsh. But a friend outside Harsh's organization holds the `view` level and **cannot write**, even to their own private subtree. A signed-out visitor can open a public link but has no data and no identity. Declaring `mcp` connectors bars public-link sharing.

---

## 1. Why the page reloads or loses state on Android Chrome

### Causes, from primary sources

| Cause | What happens | Source |
|---|---|---|
| OS kills Chrome's renderer under memory pressure | Chrome on Android sets no soft process limit and "relies on the OS to discard processes". Android's low-memory killer kills background and cached processes first ("Background apps are first to be killed"). Device makers can change its behaviour. | [S1], [S2], [S3] |
| Chrome discards a hidden tab | A discarded page runs no JavaScript at all, and **no event fires at discard**. The tab reloads when you return to it. `document.wasDiscarded` is true on that reload. | [S4], [S5] |
| What survives a discard or kill | Chrome restores "form content, scroll position and so on … the same way they would be during forward/backward navigation". JS state and DOM built by script are lost. | [S5] |
| A new artifact version is published | "Every open view live-reloads to it". The room doc says the same thing: "A new version reloads every view and empties the room." This applies whenever Harsh (or a Claude Code session) republishes during v2 work while the page is open on the phone. | [C-artifact L11–15], [C-room L64–65] |
| The claude.ai frame itself is reloaded | The page lives inside the claude.ai viewer (`window.claude` exists "before any of your script runs" only when framed). Reloading or reopening claude.ai reloads the frame. A copy opened top-level gets `use()` → `null`. | [C-claude L16–30] |
| Opening from a Chrome home-screen shortcut | **Not verified.** A shortcut most likely makes a fresh navigation to the URL rather than resuming the old tab. The result is the same as a reload. | — |

On top of that, v1 shows the start page after *any* reload. `enterSession()` writes `ds.last` (`src/doubt-stack.html` L1147), but nothing ever reads it. The page boots with `goStart()` unconditionally (L1389). Per the map, v1 bugs are out of scope; this goes on the v2 feature list.

A reload while an answer is streaming loses the answer text. v1 saves the question when it is asked, but saves the answer only when the call settles (`run()` L1040–1076, `nodeDoc()` L1107–1110). If the page dies mid-stream, that `finally` never runs. **Not verified:** whether generation, and its cost to the viewer, stops when the page dies. The contract only promises that `abort()` tells Claude to stop [C-sample L292–300].

### What a page can do

1. **Save on hidden, synchronously.** `visibilitychange → hidden` is "the last event that's reliably observable by the page" [S6], and the Page Lifecycle guide says to persist state then, not on `unload`/`beforeunload`/`pagehide` [S4]. Use `localStorage` for this snapshot because it is synchronous. A `db` write is async and may not finish before the process dies (an inference from "no event fires at discard").
2. **What to save:** current Lesson id, the open doubt chain (ids), a scroll anchor (`data-blk` key and offset) rather than a pixel `scrollY`, any unsent draft text, and the partial text of a streaming answer with status `stopped`. That way a reload shows the partial answer with "Try again".
3. **Restore on load before first paint of the start page.** Read the `localStorage` snapshot, then confirm against `db`. If `document.wasDiscarded` is true, a short "Restored where you left off" note helps [S4]. **Not verified:** whether `wasDiscarded` is set inside a cross-origin iframe.
4. **`localStorage` caveats on this platform.** Each artifact has its own origin. Storage "survives republishes to the same URL", is per viewer and per browser, and "can come back empty, or the accessor can throw" in private windows or previews [Artifact tool]. Chrome partitions iframe storage by top-level site since Chrome 115 [S7]. So the Claude Android app and a Chrome tab will not share it. Keep the durable copy in `db`.
5. **`sessionStorage`** survives reloads and restores within one tab and dies with the tab [S8]. The contract itself suggests it for input that must survive a publish-triggered reload [C-artifact L38–41]. It is fine for the per-tab snapshot but not for cross-device resume.
6. **`db` for resume across devices.** Add a small per-viewer doc (e.g. `data/users/<uid>/state`). Write it on a real change, one write at a time, and "never from … a timer that rewrites unchanged or clock-derived values" [C-db L348–355].

## 2. Memory and size budget; long Lessons on a low-end phone

- **Documented limits:** the published page is capped at 16 MB, with `data:` URIs counting toward that [Artifact tool]. `sample` input is capped at 256 KiB [C-sample L143–145, L226–230]. A `db` document is capped at 256 KiB [C-db L486–496]. **No JS heap or DOM budget is documented** in any 0.2.82 type definition or in the Artifact tool text. The OS and Chrome set the real limit.
- **Process sharing on weak phones:** on Android devices under 2 GB of RAM, Site Isolation is off "to avoid requiring multiple renderer processes in a given tab" [S1]. So the artifact's cross-origin frame most likely shares a renderer, and its memory, with the claude.ai shell. That is an inference from [S1], not measured. The Claude Android app shows artifacts in its own host [C-downloads L30–35]. Android WebView "currently only supports a single renderer process in most cases" [S1].
- **Detecting a weak device:** `navigator.deviceMemory` gives coarse GiB (powers of two, clamped). It works only in secure contexts and is not Baseline [S9]. A page could use it to pick a lighter mode.
- **How v1's DOM grows:**
  - `renderSession()` builds every main Turn and attaches *every* doubt in the Lesson (L606–616).
  - Folding only toggles `hidden` (L761), so folded cards stay in memory.
  - Each doubt adds about 29 elements of card chrome (counted from `buildDoubtNode`, four inline SVG icons included) plus its answer blocks.
  - **Estimate, not measured:** a Lesson with 5 main Turns and 40 doubts comes to roughly 3,000 elements, before text nodes and highlight `<mark>` splits. Lighthouse warns above ~800 body nodes and fails above ~1,400 [S10]. Measuring needs the Playwright harness, which is not installed in this environment.
- **What helps:**
  - Build folded doubt cards lazily, keeping only the chip until the doubt is opened.
  - Drop the DOM of main Turns far from the reading position.
  - Put `content-visibility: auto` and `contain-intrinsic-size: auto …` on each Turn section. This skips style, layout and paint for offscreen content while keeping it in the DOM and accessibility tree, and it is supported in all major engines [S11].
  - Lighthouse also recommends creating nodes only when needed, or windowing [S10]. With anchors stored against markdown (a map item), re-rendering a Turn on demand becomes cheap.

## 3. What changed from 0.2.67 to 0.2.82 that matters to Doubt Stack

**Version facts.** The live artifact reports "contract 0.2.67 · capabilities db, downloads, sample, user" [Artifact read]. Republishing without `capabilities` keeps the stored declaration *and* the contract pin. Upgrading needs `contract: "latest"` [skill]. The skill now serves 0.2.83. Its only difference from 0.2.82 is a doc change to `artifact.metadata()` (checked by diffing the two bundles).

**Caveat:** I could not get the 0.2.67 type definitions; only 0.2.82 and 0.2.83 are on disk. The "v1 uses" column comes from the v1 code and CLAUDE.md, which reflect 0.2.67. Items marked *not in v1* may have existed in 0.2.67 without being used.

| Area | In 0.2.82 | v1 uses? | Why it matters |
|---|---|---|---|
| `sample` streaming | `onText({text, delta})`. `text` is still the whole answer. [C-sample L251–290] | `text` only | No change needed. |
| `sample.json`, `sample.limits()` | Parsed-JSON variant; local limits probe (`maxPromptBytes` 262144, `images`, `tools`) [L187–206, L559–583] | not in v1 | Short question titles, revision quizzes, flashcards. |
| `tools` | Page functions Claude may call. Each round is a separate paid request; a 3-round default-tier call takes 30–90 s; never cached [L431–463, L478–500] | not in v1 | The tutor could pull more of the Lesson on demand (e.g. `getParagraph(id)`) instead of being sent everything. Cost and latency are real on a phone. |
| `images` | Needs `{sample: {images: true}}`; downsized to ~1.2 MP [L59–68, L319–337] | not in v1 | Photo of a textbook page or handwritten working as a doubt. |
| `model`, `effort` | Named model id only "when the person … asked for a particular model"; falls back to `modelTier` silently; `modelApplied` reports it. For pages from outside the viewer's org, "only a released model answers". `effort` is `low`/`medium`/`high` [L355–391, L555] | not in v1 | Settings could offer named models or effort. Tiers remain the default. |
| `cache` | `false`, default 5 min, or `{gcTime ≤ 24 h, refresh}` [L393–429] | `cache: false` | Unchanged for chat. |
| Errors | adds `tools_unavailable`, `images_unavailable`, `image_rejected`, `invalid_json`, `queue_overflow` [L677–696] | partial | Map the new codes. |
| **Session or history** | **None.** "Each call is independent and memory-less"; the page keeps the turns; 256 KiB cap [L22–28, L226–230] | — | Long Lessons still need page-side clipping or summarising. Nothing on the platform holds a conversation. |
| `room.sendToClaudeSession` | Hands ≤4 KiB of JSON from a viewer's click to *their own* Claude conversation, staged or sent [C-room L19–21, L323–345] | not in v1 | "Take this doubt to a full Claude chat" escape hatch. It is not a session API for the page. |
| `mcp` | Calls the viewer's claude.ai connectors with their credentials. The manifest names each server and tool, consent is per connector, and "a viewer-consented grant that bars public sharing". `host:` servers work only in the Claude app and only for the owner [C-mcp L1–16, L88–126; skill] | not in v1 | Web search only if a viewer has a search connector (see ticket 05). Claude Docs `batch` can create a new Doc owned by the viewer (≤32 KB markdown, no TeX) [C-mcp L17–51]. That could export revision notes. |
| `db` access rules | `rules` by level (`view`/`interact`/`admin`/`owner`), `{self}` subtrees, ≤64 rules [C-db L19–117] | defaults | Defaults suit a private per-viewer app. |
| `db` limits | doc ≤256 KiB and ≤32 deep; **≤25,000 documents per artifact database, all viewers together**; a total-size cap (size not stated) and an organization database cap; ≤64 subscriptions per view; queries scan the collection, so keep them to "hundreds to low thousands" [C-db L138–165, L429–459, L486–496] | one doc per node | v1 stores one document per Topic plus one per node. A 40-doubt Lesson is 42 documents, so about 600 such Lessons fill the cap *across every viewer*. Aggregating nodes per Lesson into fewer documents would buy headroom. |
| `db` extras | `onSnapshot` live updates; `acquire` leases; `update` merges [C-db L358–420] | `get`/`set` | A lease could stop two open tabs (phone and laptop) writing the same Lesson. |
| `user.can()`, `profiles`, scopes | `can("data.write")`; ids scoped to the owning organization [C-user L61–87, L126–143] | `id()` | Gate the save UI up front instead of waiting for `invalid_argument`. |
| `files.asSampleTools()` | Gives `sample` read tools over a Claude Code project [C-files L157–161] | not in v1 | Out of scope unless study material lives in a project. |

## 4. What a viewer gets when Harsh shares the artifact

From Harsh's artifact, the Share menu offers "anyone with the link" and email invites to people outside the organization. It adds that "a public link can still be unavailable for what this page uses" [Artifact read].

- **Who pays for `sample`:** the viewer. A call "spends the VIEWER's own Claude usage". The first call in a view asks for consent [C-sample L45–57]. Usage limits reject with `rate_limited` [L653–658].
- **Whose `db` space:** the *artifact's* single store. It is "erased when the artifact is deleted" [C-db L5–9]. Each viewer's `data/users/<id>/` subtree is private, "including from the artifact's owner" [C-db L226–245]. So Harsh cannot see a friend's Lessons, but they count toward this artifact's 25,000-document cap and size cap [C-db L486–496].
- **Can a friend save?** Probably not, if they are outside Harsh's organization (on a personal plan the organization is effectively Harsh). Every signed-in visitor from outside the organization, "by public link or email invitation", holds `view`. `view` never writes, "their own `data/users/<id>/` subtree included" [C-db L92–104]. Writes then reject `invalid_argument`, and v1 turns saving off with a toast. The exception is an outside person invited by email as **Editor**, while the artifact is not also shared by link. They hold `admin`, which also lets them publish new page versions [C-db L10–17, L79–83]. Members of a Team/Enterprise organization at Contributor or above can save.
- **Without a claude.ai account:** public artifacts can be opened "signed in or not" [C-assets L84–85]. But "a signed-out visitor has no data at all" [C-db L102], `user.id()` is `null` [C-user L101–105], and `room` refuses them [C-room L59–60]. `sample` runs "on the viewer's own Claude account" [C-sample L2–4]. **Not verified:** the exact behaviour for a signed-out viewer (whether `use("sample")` resolves `null` or calls reject). Either way, a signed-out visitor cannot ask questions or save. They see the static example Lesson only.
- **Connector pages can't go public:** declaring `mcp` connectors "bars public sharing" [skill].

## Not verified

- When each 0.2.82 feature was introduced relative to 0.2.67, because the 0.2.67 type definitions were not available.
- The exact `db` total-size cap and organization database cap, which the type definitions do not state.
- What a Chrome home-screen shortcut does to an existing tab.
- Whether `document.wasDiscarded` and `visibilitychange` behave the same inside the cross-origin artifact frame.
- Whether a `sample` call keeps generating, and costing, after the page dies.
- The exact `sample` behaviour for a signed-out viewer.
- The DOM size of a real long Lesson. The 3,000-element figure is an estimate from reading the code.

## Sources

Platform (primary):
- [C-*] Artifact runtime type definitions, contract 0.2.82, served by the `artifact-capabilities` skill (bundle `fc762c4b…/artifact-capabilities/0.2.82/*.d.ts`). Line numbers refer to those files. `C-sample` = `sample.d.ts`, `C-db` = `db.d.ts`, and so on. The 0.2.83 bundle is identical except for `artifact.d.ts` L560–566.
- [skill] `artifact-capabilities` SKILL text (contract 0.2.83): `mcp` "bars public sharing"; omitting `capabilities` "preserves the artifact's stored contract pin"; `contract: 'latest'` upgrades.
- [Artifact tool] The Artifact tool's own description: the 16 MB page cap and the browser-storage rules (per-artifact origin, survives republish, may be empty or throw).
- [Artifact read] `Artifact` `action: "read"` of https://claude.ai/artifact/MSL1eNKHKbZE65zuQfEEeM on 2026-10-16. Header: "contract 0.2.67 · capabilities db, downloads, sample, user", plus the Share-menu options quoted above.
- v1 source: `src/doubt-stack.html` (line numbers as cited).

Browser and OS:
- [S1] Chromium, *Process Model and Site Isolation*: https://chromium.googlesource.com/chromium/src/+/main/docs/process_model_and_site_isolation.md
- [S2] Android Developers, *Memory allocation among processes* (updated 2026-09-21): https://developer.android.com/topic/performance/memory-management
- [S3] Android Developers, *Processes and app lifecycle*: https://developer.android.com/guide/components/activities/process-lifecycle
- [S4] Chrome for Developers, *Page Lifecycle API*: https://developer.chrome.com/docs/web-platform/page-lifecycle-api
- [S5] Chrome for Developers blog, *Tab Discarding in Chrome* (2015): https://developer.chrome.com/blog/tab-discarding
- [S6] MDN, *Document: visibilitychange event*: https://developer.mozilla.org/en-US/docs/Web/API/Document/visibilitychange_event
- [S7] Privacy Sandbox, *Storage partitioning*: https://privacysandbox.google.com/3pcd/storage-partitioning
- [S8] MDN, *Window.sessionStorage*: https://developer.mozilla.org/en-US/docs/Web/API/Window/sessionStorage
- [S9] MDN, *Navigator.deviceMemory*: https://developer.mozilla.org/en-US/docs/Web/API/Navigator/deviceMemory
- [S10] Chrome for Developers, *Avoid an excessive DOM size* (Lighthouse): https://developer.chrome.com/docs/lighthouse/performance/dom-size
- [S11] web.dev, *content-visibility*: https://web.dev/articles/content-visibility
