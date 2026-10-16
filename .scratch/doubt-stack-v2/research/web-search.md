# Research: how could each candidate platform do web search?

Ticket: [05-web-search](../issues/05-web-search.md) · Map: [Doubt Stack v2](../map.md)
Researched: 2026-10-16. Sources are listed at the bottom; `[S1]`-style tags point to them.

## Short answer

| Platform | Search built in? | How | Extra cost per search | Openable sources for the reader? |
| --- | --- | --- | --- | --- |
| 1. claude.ai artifact | **No** | Only through a search connector (Exa or Tavily) that **each viewer adds themselves**, called from a `sample` page tool via `mcp.callTool` | None from Anthropic. The connector's own free tier or key applies, and every tool round is another `sample` request on the viewer's plan | Only what the page itself collects from the connector's results. `sample` returns plain text with no citation blocks |
| 2. Claude API | **Yes**: `web_search` server tool | Add `{type: "web_search_20250305", name: "web_search"}` to `tools` | **$10 per 1,000 searches**, plus tokens for the results | **Yes.** `citations[]` on text blocks carry `url`, `title` and `cited_text`, and showing them to end users is required |
| 3. Local server running `claude -p` | **Yes**: the `WebSearch` tool | `--allowedTools WebSearch` (it needs approval otherwise) | No per-search fee is documented on a Pro or Max plan; it counts as usage. With an API key, the API rate applies | Partly. The structured tool result gives `{title, url}` pairs, but the answer text has no citation blocks |
| 4. Claude Code mod | **Indirectly** | `$.tool.call({tool: "WebSearch", ...})`, `$.prompt.submit` (starts a full turn with tools), `$.mcp.call` to a search connector, or `$.http.fetch` to a search API | Same as 3, or the search provider's own price | The same `{title, url}` pairs as 3, or whatever the provider returns |
| 5. Agent SDK | **Yes**: the same `WebSearch` tool as 3 | `allowedTools: ["WebSearch"]` | Same as 3. A product shipped to other people must use an API key | Same as 3 (`WebSearchOutput` is typed) |

The two platforms with first-class search are the Claude API and Claude Code (2, 3 and 5). Of those, only the raw API returns sentence-level citations a reader can click. On the artifact, search exists only for viewers who have connected a third-party search connector.

---

## 1. claude.ai artifact

**`sample` cannot search by itself.** The type definitions say a `sample` call "cannot browse, remembers nothing between calls, has no tools except the page functions you pass in `options.tools`" [S1, lines 22–28]. A page tool's `execute` "Runs in the page" [S1, lines 488–499], and the page cannot fetch other sites (the CSP in CLAUDE.md, constraint 2).

**The route that works: a page tool that calls a connector.** `sample` hands each `execute` a `context.signal` with the advice to "Hand it on (`mcp.callTool(..., {signal})`)" [S1, lines 503–507], so a page tool can call a connector. The `mcp` capability "lets a page call the viewer's claude.ai connectors" with the viewer's credentials [S3]. The flow:

1. The manifest declares `capabilities: {sample: {}, mcp: {servers: [{server: "Exa", tools: ["web_search_exa"]}]}}`. The `tools` list must name each tool the page calls [S3].
2. The page passes `sample(input, {tools: [{name: "search", execute: (i, ctx) => mcp.callTool("Exa", "web_search_exa", {...}, {signal: ctx.signal})}]})`.

**No search connector is available to every viewer.** `mcp` reaches only connectors the viewer has added, plus Claude's own per-artifact servers (today only `artifacts_data`) [S2, lines 10–15]. If a viewer has no connector with the declared name, the call fails with `server_not_connected`, and the suggested copy is "Add {server} in claude.ai Settings → Connectors" [S2, lines 195–201]. The only connector Anthropic provides without setup is Claude Docs [C9], and it cannot search. A search of the connector directory found two general web-search connectors, **Exa** (`https://mcp.exa.ai/mcp`, tools `web_search_exa`, `get_code_context_exa`) and **Tavily** (`https://mcp.tavily.com/mcp`, tools `tavily_search`, `tavily_extract`, `tavily_crawl`, `tavily_map`, `tavily_research`). Neither is connected on Harsh's account [S4].
- Exa: "No API key is required to get started" for keyless, rate-limited use. Free credits come at signup [S5]. Exa's docs list `web_search_exa` and `web_fetch_exa`, while the directory entry lists `web_search_exa` and `get_code_context_exa`. Check `listTools()` before naming tools in the manifest.
- Tavily: API key or OAuth auth [S6]. 1,000 free credits a month, then $0.008 per credit [S7].

**Limits and cost**
- Every tool round is "a separate paid request on the viewer's account that re-reads everything so far; a call that uses two tools is three requests". A three-round call on the `default` tier commonly takes 30–90 s. Calls with tools are never cached [S1, lines 442–451]. Tools exist only where `sample.limits()` reports `tools` (otherwise the call fails with `tools_unavailable`) [S1, lines 450–451, 566–583].
- A tool result can be at most 32 KB, and `execute` is aborted after 150 s [S1, lines 491–494].
- Consent: declaring `mcp` is "a viewer-consented grant that bars public sharing" [S3]. The first call on each connector asks the viewer [S2, lines 88–98].
- Another option, `host:claude_browser`, lets a page "read or act on other websites", but only inside a Cowork session of the desktop app, with a prompt for each site [S3]. For now only the artifact's owner can use host servers [S2, lines 123–124]. That rules it out as a general search path.

**Citations.** `sample` resolves to `{text, truncated, modelTierApplied, modelApplied?}`, which has no citation field [S1, lines 534–556]. Openable links exist only if the page's `execute` keeps the URLs from the connector result and the page renders them itself. The prompt can also ask the tutor to cite URLs inline, but those are model-written and unchecked. Tavily says its results include "URLs, titles, and content" [S6]. Exa's docs do not list result fields [S5], so a real call is needed to learn the shape.

## 2. Claude API (the web search tool)

- **How:** a server tool. "The API runs the searches and provides Claude with the results", possibly several times per request [A1]. Versions: `web_search_20250305` (basic), `web_search_20260209` (adds dynamic filtering, where Claude filters results in code execution before they enter context), and `web_search_20260318` (adds `response_inclusion`) [A1]. Dynamic filtering needs Claude 4.6 or later. Models without programmatic tool calling need `allowed_callers: ["direct"]` [A1].
- **Controls:** `max_uses` (going over it returns the `max_uses_exceeded` error); `allowed_domains` *or* `blocked_domains`, never both; `user_location` [A1]. The docs say "Simple factual queries typically use 1–3 searches" [A1]. Search is on for an organization unless an admin turns it off in the Console [A1].
- **Platforms:** the Claude API, Claude Platform on AWS and Microsoft Foundry. Google Cloud has the basic version only. "Web search is not available on Amazon Bedrock" [A1].
- **Price:** "**$10 per 1,000 searches**, plus standard token costs for search-generated content". Results count as input tokens in the turn that fetched them and in every later turn. A failed search is not billed [A1]. Usage appears as `usage.server_tool_use.web_search_requests` [A1].
- **Web fetch (a companion tool):** "no additional cost" beyond tokens. It can fetch only URLs that already appeared in the conversation, for example in earlier search results [A2].
- **Citations: yes, and they are required.** "Citations are always enabled for web search". Each `web_search_result_location` carries `url`, `title`, `cited_text` (up to 150 characters) and `encrypted_index`, and these fields do not count as tokens [A1]. "When displaying API outputs directly to end users, citations must be included to the original source" [A1]. Multi-turn chats must send back `encrypted_content` and `encrypted_index` unchanged [A1]. For Doubt Stack, which stores turns as plain markdown, this means **keeping the raw content blocks** (or re-asking without them) on any turn that searched.
- Errors come back as HTTP 200 with a `web_search_tool_result_error` block (`too_many_requests`, `max_uses_exceeded`, `query_too_long`, …). Long turns can stop with `pause_turn`, which the caller has to continue [A1].

## 3. A local server driving `claude -p` (the WebSearch tool)

- **What it is:** "WebSearch runs a query against Anthropic's web search backend and returns result titles and URLs. It doesn't fetch the result pages", so Claude follows up with WebFetch. It "may issue up to eight backend searches per call", and it takes `allowed_domains` or `blocked_domains` [C1]. "The search backend is not configurable". To use another provider, add an MCP server [C1]. It is available on the Claude API, Claude Platform on AWS and Foundry, partly on Google Cloud, and not on Bedrock [C1].
- **Permissions:** WebSearch requires approval [C1, C2]. Its rules take no specifier: a bare `WebSearch` in allow or deny is the only form [C1]. In `-p` you pre-approve tools with `--allowedTools`. Under `dontAsk`, or `--permission-prompts none`, any call that would prompt is denied [C3]. A Doubt Stack server would run `claude -p ... --allowedTools "WebSearch,WebFetch" --permission-mode dontAsk --output-format stream-json`. A WebFetch domain rule is `WebFetch(domain:...)` [C1].
- **Limits:** "An interactive terminal session has a limit of 200 WebSearch calls". The cap can be raised with `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` but not turned off, and it refills at about 100 an hour from v2.1.290 [C1]. *Unverified:* the docs say "interactive terminal session", so whether `-p` runs share this cap is not stated.
- **Plan usage:** with a claude.ai login, "Claude Max and Pro subscribers have usage included in their subscription" [C4]. *Unverified:* no source says whether a search draws on plan limits any differently from ordinary tokens. With an API key (always so under `--bare`, which "doesn't use your subscription login" [C3]), the API rates in section 2 apply. `--output-format json` reports `total_cost_usd` [C3], but that figure is a client-side estimate [C10].
- **Citations:** the structured result is `WebSearchOutput = {query, results: Array<{tool_use_id, content: Array<{title, url}>} | string>, durationSeconds, searchCount?}` [C6; C7]. In the stream, the user message carrying a `tool_result` has `tool_use_result` set to that object [C6]. So a server can collect `{title, url}` pairs for each search and show them as a sources list. The answer text has no API-style citations tied to sentences. Claude Code's WebSearch tool description (as seen in a v2.1.280 session) tells the model to end with a "Sources:" list of markdown links, so links usually appear in the text as well (observed, not documented).

## 4. A Claude Code mod

The ticket assumed "Mods have `$.model.complete` and `$.model.fork`, both tool-less." That is correct for those two calls: `complete` has "Tools: None", and `fork` sends "Claude's tools, which the model can't call" [M1]. **But mods have four other routes to search:**

1. **`$.tool.call`:** "Calls a tool: the event `tool.call`, the same call the engine makes for the model's tool calls", running "the permission check and its dialog, then the tool". `$.tool.list()` returns "built-in and MCP alike" [M4, `tool` namespace]. The typed input for `WebSearch` is `{query, allowed_domains?, blocked_domains?}` [M4]. So `$.tool.call({tool: "WebSearch", query})` should return the `{title, url}` results directly. *Unverified: read from the types only, not tested in a running mod.*
2. **`$.prompt.submit({text})`** "start[s] a new turn" once the session is idle [M1]. That is a full Claude Code turn with every tool, WebSearch included, under the session's permissions.
3. **`$.mcp.call(server, tool, args)`** reaches any MCP server the session has connected, with "No permission prompt" [M4]. claude.ai connectors such as an Exa connector show up in Claude Code automatically when you sign in with a claude.ai subscription [C9].
4. **`$.http.fetch(url)`** reaches any http(s) API with "the same permissions as the user running Claude Code" [M1]. Limits: 30 s per call, 4 MiB response, 5 redirects [M2]. A mod can also register its own tool with `$.tool.register` and serve it through a `tool.call` hook that uses `$.http.fetch` [M1].

- **Cost:** `$.model` calls "bill to the user's plan, API key, or cloud provider" [M1]. Routes 1 and 2 cost what section 3 costs. Routes 3 and 4 cost whatever the provider charges.
- **Caveats:** the API is early access. The types file says "this surface may change between releases without notice" [M4]. Hooks run in `-p` and in cloud sessions, but mod UI draws only in the terminal, the Desktop app and VS Code [M3].
- **Citations:** route 1 gives the same `{title, url}` pairs as section 3. Routes 3 and 4 give whatever the provider returns.

## 5. Agent SDK

- The SDK has "the same tools … that power Claude Code", and its built-in tools "search the web" [C5]. It uses the same `WebSearch` tool with the same typed input and output as section 3 [C6; C7]. Permissions work through `allowedTools` / `disallowedTools` and `permissionMode`. Pairing `allowedTools` with `permissionMode: "dontAsk"` gives a locked-down agent [C8].
- **Cost:** per-model usage includes `webSearchRequests`, and the result usage includes `server_tool_use.web_search_requests` [C6]. `total_cost_usd` and `costUSD` are "client-side estimates, not authoritative billing data" [C10].
- **Auth constraint:** "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods" [C5]. If Doubt Stack becomes a product for other people, each search costs the API rate from section 2. *Unverified:* the docs do not say whether a personal tool Harsh runs only for himself on his own claude.ai login counts as "offering" it. The same question applies to 3.
- **Citations:** same as section 3.

---

## Implications for the v2 platform choice (input for ticket 09)

- If **citations the reader can open** matter (they suit study notes and revision), the **Claude API** is the only option with per-sentence citations built in. It costs $10 per 1,000 searches plus tokens, and the stored turn format must keep the encrypted blocks.
- Claude Code paths (**`claude -p`, SDK, mod**) get search "free" on a subscription, as far as the docs say, and return URL lists that the UI can render as a sources strip under the answer.
- The **artifact** can search only for viewers who add Exa or Tavily themselves. Each search costs an extra `sample` round, and the page must collect the links itself. That works for Harsh alone, but it is a poor fit if v2 is a product (ticket 08).

## Not verified / open

- Whether `claude -p` sessions share the 200-search interactive cap.
- Whether WebSearch on a Pro or Max plan uses plan limits any differently from ordinary tokens.
- Whether `$.tool.call({tool: "WebSearch"})` works from a mod as the types suggest (not exercised).
- The exact result shape of the Exa connector's `web_search_exa`, and which Exa tool names the directory connector exposes (the docs and the directory listing differ).
- Whether personal use of `claude -p` or the SDK on one's own claude.ai login falls under the "third party developers" restriction.
- Nothing here was run live. No searches were made through any of these platforms.

## Sources

- **[S1]** `sample.d.ts`, runtime contract **0.2.83**, served by the `artifact-capabilities` skill in this session (CLAUDE.md still says 0.2.67). Line numbers refer to that file.
- **[S2]** `mcp.d.ts`, runtime contract 0.2.83, same skill.
- **[S3]** `artifact-capabilities` skill text (the `mcp` and `sample` sections and the host-server notes), loaded 2026-10-16.
- **[S4]** Anthropic connector directory, searched through the `search_mcp_registry` tool on 2026-10-16 with keywords "web search", "exa", "tavily", and others.
- **[S5]** Exa MCP docs: https://exa.ai/docs/reference/exa-mcp
- **[S6]** Tavily MCP docs: https://docs.tavily.com/documentation/mcp
- **[S7]** Tavily pricing: https://www.tavily.com/pricing
- **[A1]** Web search tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool
- **[A2]** Web fetch tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool
- **[C1]** Claude Code tools reference (WebSearch and WebFetch behaviour, session search limit): https://code.claude.com/docs/en/tools-reference
- **[C2]** Claude Code permissions: https://code.claude.com/docs/en/permissions
- **[C3]** Run Claude Code programmatically (`-p`, `--allowedTools`, `dontAsk`, `--bare`): https://code.claude.com/docs/en/headless
- **[C4]** Manage costs: https://code.claude.com/docs/en/costs
- **[C5]** Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview
- **[C6]** Agent SDK TypeScript reference (`WebSearchInput`, `WebSearchOutput`, `tool_use_result`, `ModelUsage`): https://code.claude.com/docs/en/agent-sdk/typescript
- **[C7]** Agent SDK Python reference (WebSearch input and output): https://code.claude.com/docs/en/agent-sdk/python
- **[C8]** Agent SDK permissions: https://code.claude.com/docs/en/agent-sdk/permissions
- **[C9]** Claude Code MCP, "Use MCP servers from claude.ai": https://code.claude.com/docs/en/mcp
- **[C10]** Agent SDK cost tracking: https://code.claude.com/docs/en/agent-sdk/cost-tracking
- **[M1]** Use the mods API: https://code.claude.com/docs/en/plugins/mods/api
- **[M2]** Mods reference (limits): https://code.claude.com/docs/en/plugins/mods/reference
- **[M3]** Mods overview ("Where mods run"): https://code.claude.com/docs/en/plugins/mods/overview
- **[M4]** Mods type declarations, `anthropics/claude-code` repo, written by Claude Code 2.1.277: https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts (`$.tool`, `$.mcp.call`, `WebSearch` input and output types)
