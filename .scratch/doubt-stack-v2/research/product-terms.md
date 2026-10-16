# Research: can Doubt Stack run on each user's own Claude plan?

Ticket: [03 — Is a product that runs on each user's own Claude plan allowed?](../issues/03-product-terms.md)
Researched: 2026-10-16. Every quote below was copied from the live page on that date.

> **Not legal advice.** This is a reading of Anthropic's published terms and docs by a coding agent, done to inform a product decision. The terms change often (one change takes effect on 12 Nov 2026, see below). Before charging money or launching to strangers, confirm with Anthropic: the docs themselves say to [contact sales](https://www.anthropic.com/contact-sales) about authentication questions.

## Answer in one table

| # | Path | Verdict | Who pays |
|---|------|---------|----------|
| 1 | Published claude.ai artifact, viewers' plans pay for `sample` | **Allowed, and promoted by Anthropic.** Limits on who can use the Claude features (see below). | Each viewer's plan |
| 2 | Local app that drives the user's own installed `claude` CLI (the T3 Code pattern) | **Grey area.** Some wording supports it and some cuts against it. Lowest-risk form: unmodified binary, user signs in through Anthropic's own flow, the app never touches tokens, no reselling. Ask Anthropic before shipping. | Each user's plan |
| 3 | Agent SDK app that signs users in with their claude.ai account | **Not allowed** without Anthropic's prior approval. | n/a |
| 4 | Bring your own API key | **Allowed.** Each user takes on Anthropic's Commercial Terms and their own bill. Handle keys carefully. | Each user's API account |
| 5 | Hosted app that pays for the API itself | **Allowed.** This is the standard case in the Commercial Terms. Harsh carries the Usage Policy duties and the cost. | Harsh |
| 6 | Claude Code plugin or mod given to others | **Allowed to distribute.** The model calls bill to each user's own plan or key. Anthropic's directory adds a review step. | Each user's plan or key |

## Which terms apply

- **Consumer Terms** (effective 8 Oct 2025) cover claude.ai, Pro and Max. They say: "Our Commercial Terms of Service govern your use of any Anthropic API key, the Anthropic Console, or any other Anthropic offerings that reference the Commercial Terms of Service. For clarity, this does not include Claude.ai or Claude Pro use for individuals or entities." [consumer-terms](https://www.anthropic.com/legal/consumer-terms)
- **Commercial Terms** (effective 17 Jun 2025) cover API keys and the Agent SDK. [commercial-terms](https://www.anthropic.com/legal/commercial-terms). The Agent SDK docs say: "Use of the Claude Agent SDK is governed by Anthropic's Commercial Terms of Service, including when you use it to power products and services that you make available to your own customers and end users". [agent-sdk/overview](https://code.claude.com/docs/en/agent-sdk/overview)
- **Claude Code** is covered by both: "Commercial Terms of Service - for Team, Enterprise, and Claude API users" and "Consumer Terms of Service - for Free, Pro, and Max users". [legal-and-compliance](https://code.claude.com/docs/en/legal-and-compliance)
- **Usage Policy** applies to every user, including "the end users of products or services integrating Claude." The version in force is dated **15 Sep 2025** ([archive](https://www.anthropic.com/legal/archive/22742366-2ef0-4c7a-a833-6523f10d3944)). A new version is already posted at [anthropic.com/legal/aup](https://www.anthropic.com/legal/aup) with "Effective November 12, 2026". The new version adds the clause about consumer subscriptions quoted under path 2.

## Rules that touch every path

**Consumer Terms, §3** ([consumer-terms](https://www.anthropic.com/legal/consumer-terms)). You may not use the Services:
- "To develop any products or services that compete with our Services, including to develop or train any artificial intelligence or machine learning algorithms or models or resell the Services."
- "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise."

**Consumer Terms, §2:** "You may not share your Account login information, Anthropic API key, or Account credentials with anyone else. You also may not make your Account available to anyone else." Also: "You must be at least 18 years old or the minimum age required to consent to use the Services in your location, whichever is higher." This matters for any path where a student uses their own claude.ai account.

**Claude Code legal page, "Authentication and credential use"** ([legal-and-compliance](https://code.claude.com/docs/en/legal-and-compliance)). This is the most direct statement on paying with a user's plan:
> "**OAuth authentication** is intended exclusively for purchasers of Claude Free, Pro, Max, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."
>
> "**Developers** building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication through Claude Console or a supported cloud provider. Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, or Max plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow."
>
> "This does not restrict how customers provision and manage their own API keys … Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under *Can customers offer Claude Code in their products?* above."
>
> "Anthropic reserves the right to take measures to enforce these restrictions and may do so without prior notice."

The same page also says: "Advertised usage limits for Pro and Max plans assume ordinary, individual usage of Claude Code and the Agent SDK."

**Usage Policy duties for a product with outside users** (current version, Additional Use Case Guidelines):
- "All consumer-facing chatbots, including any external-facing or interactive AI agent, must disclose to users that they are interacting with AI rather than a human. This disclosure must be provided at a minimum at the beginning of each chat session." (The 12 Nov 2026 version adds "or in the product interface".)
- "Products serving minors, including organizations providing minors with the ability to directly interact with products that incorporate our API(s), must comply with the additional guidelines". Those [guidelines](https://support.claude.com/en/articles/9307344-responsible-use-of-anthropic-s-models-guidelines-for-organizations-serving-minors) list measures such as "Age verification systems" and compliance with laws such as COPPA. This matters only if v2 targets school students under 18.
- Education is high-risk only for decisions such as "grading an exam or assessment that determines admission, graduation, licensure, or certification". A study reader that explains material falls under "General information or educational content", which the policy lists as not high-risk.

---

## Path 1: published artifact where each viewer's plan pays

**Verdict: allowed, and Anthropic promotes this model.**

From the support article [What are artifacts and how do I use them?](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them), section "Artifacts that use Claude":
> "Describe what you want, Claude writes the code, and the app runs on Anthropic's infrastructure. People using it sign in with their Claude account and interact with their own instance."
>
> "No API keys are required, and there's no cost to you. Whether your artifact helps 10 people or 10,000, sharing is free, and usage counts against each person's own plan limits rather than yours."

The `sample` type definitions say the same. These ship with Anthropic's artifact-capabilities skill (runtime contract 0.2.67, `sample.d.ts`; there is no public URL):
> "ask Claude from the published artifact, on the viewer's own Claude account" … "A call that reaches Claude spends the VIEWER's own Claude usage, so the first call in a view asks the viewer to allow it".

**Limits that shape the product.** These come from [Share artifacts](https://support.claude.com/en/articles/9547008-share-artifacts) and the [Claude Code artifacts docs](https://code.claude.com/docs/en/artifacts):
- **Viewers need a signed-in Claude account to use the Claude features.** A public link "anyone on the internet can open, with no claude.ai sign-in required". The docs state outright that connector calls "don't run for a viewer who opens the public link without signing in to claude.ai". For legacy artifacts: "Anyone with the link can view and use it without a Claude account. They're asked to sign up only for features that use Claude." The Consumer Terms minimum age (18+) applies to that account.
- **Email invites from outside your organisation lose the Claude features:** "People you invite from outside your organization can't invite others or change sharing settings. Parts of the artifact that use Claude or your connectors don't work for them." On a Pro or Max plan, share with "Anyone with the link" rather than by email invite.
- On Pro and Max, the sharing choices are "Only you" or "Anyone with the link".
- The page "can't authenticate viewers itself" ("No backend"). Viewers see `Content is user-generated and unverified.` instead of the owner's name when they are outside his organisation.

**Unclear:**
- **Charging money.** Nothing found allows or forbids charging for access to a shared artifact. The Consumer Terms ban to "resell the Services", and Anthropic presents sharing as free. Putting a paid wall in front of other people's plan usage is untested and would need Anthropic's confirmation.
- **Free-plan viewers.** For new artifacts, no page says whether Free-plan viewers can use `sample`. The legacy section says "People signed in on Free, Pro, or Max plans … Features that use Claude count toward their own usage limits", which suggests yes.

---

## Path 2: local app that drives the user's own installed `claude` CLI (T3 Code pattern)

**Verdict: grey area. Some wording permits it, some cuts against it, and the 12 Nov 2026 Usage Policy makes the boundary more important. Don't launch to the public on this path without written confirmation from Anthropic.**

**How T3 Code does it.** Source: [pingdotgg/t3code](https://github.com/pingdotgg/t3code) at commit `e58a485`, MIT licence. The README says "Works with your subscriptions on Claude Code, Codex, Cursor, Grok Build, OpenCode, and Google Antigravity. If they're set up on your computer, T3 Code can control them." Users are told to "install Claude Code and run `claude auth login`". [providers-claude.md](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-claude.md) says "T3 Code uses Claude Code's login and configuration." Under the hood it does not shell out to `claude -p`. It uses the **Agent SDK TypeScript package** (`@anthropic-ai/claude-agent-sdk` in `apps/server/package.json`) with `pathToClaudeCodeExecutable` pointed at the user's installed `claude` binary (`apps/server/src/provider/ClaudeProvider.ts`, `Drivers/ClaudeExecutable.ts`). The repo contains no statement of Anthropic approval. Its existence shows that Anthropic tolerates it today, not that Anthropic permits it.

**Wording in favour:**
- "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code" ([legal-and-compliance](https://code.claude.com/docs/en/legal-and-compliance)).
- The section "Can customers offer Claude Code in their products?" covers "preinstalling or running Claude Code in your products or services". It requires accepting the Commercial Terms plus two conditions: "**The Claude Code binary must not be modified.** … customers may not remove, disable, or restrict any authentication method built into it", and "**Customers may not pay for, resell, or intermediate Claude usage on their end users' behalf.** Each end user must authenticate with their own Anthropic API key, Claude subscription plan credentials, or 3P inference provider credential". This explicitly allows subscription credentials when each user brings their own.
- Claude Code documents scripting on a subscription. `claude setup-token` exists "For CI pipelines, scripts, or other environments where interactive browser login isn't available", and "This token authenticates with your Claude subscription" ([authentication](https://code.claude.com/docs/en/authentication)). That is the "where we otherwise explicitly permit it" exception to the Consumer Terms ban on automated access, at least for a user's own scripts.

**Wording against, or unclear:**
- "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication". The headless page calls `claude -p` the Agent SDK: "This page covers using the Agent SDK via the CLI (`claude -p`)." ([headless](https://code.claude.com/docs/en/headless)). So a product built on `claude -p` is plausibly "a product using the Agent SDK".
- "Anthropic does not permit third-party developers … to route requests through Free, Pro, or Max plan credentials on behalf of their users." A local app that sends a user's own prompts through that user's own login arguably acts *for* the user, not *on behalf of* users in bulk. The docs do not define this.
- The new Usage Policy (effective 12 Nov 2026) adds to "Do Not Abuse Our Platform": "Resell, proxy, or otherwise provide access to Claude through unauthorized means, including services that route requests through consumer subscriptions or misrepresent the product or client being used". A local, free, open-source app that does not proxy through a server is the most defensible form. A hosted relay in the middle is not.
- OAuth is "designed to support ordinary use of Claude Code and other native Anthropic applications", and plan limits "assume ordinary, individual usage".
- It is unclear whether the "Can customers offer Claude Code" section, with its Commercial Terms requirement, applies to a desktop app that only drives a binary the user installed. The section's examples are hosted ("e.g. in hosted sandboxes or other agent infrastructure").

**If Harsh takes this path anyway, the lowest-risk shape is:** the user installs and signs in to Claude Code themselves through Anthropic's flow. The app runs the unmodified binary on the user's own machine and never reads, stores or relays tokens. The app is free. It uses its own name and makes no claim to be Claude Code. The branding rules forbid "Claude Code" or "Claude Code Agent" as a product name ([agent-sdk/overview](https://code.claude.com/docs/en/agent-sdk/overview)).

**Technical risk to note:** "`--bare` is the recommended mode for scripted and SDK calls, and will become the default for `-p` in a future release." Also: "In bare mode, Claude Code never reads OAuth credentials or the system keychain." ([headless](https://code.claude.com/docs/en/headless)). A wrapper that relies on `claude -p` picking up the subscription login may break when that default changes.

---

## Path 3: Agent SDK app with claude.ai sign-in

**Verdict: not allowed without prior approval.**

> "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead." ([agent-sdk/overview](https://code.claude.com/docs/en/agent-sdk/overview); the same note appears in the [quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart))

The legal page adds: "developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow." The new Usage Policy clause quoted under path 2 also applies. Getting approval means talking to Anthropic, and the docs point to [contact sales](https://www.anthropic.com/contact-sales).

---

## Path 4: bring your own API key

**Verdict: allowed.** Each user holds their own API key under their own Commercial Terms agreement and is billed directly.

- The Agent SDK steers developers here: "should use API key authentication through Claude Console or a supported cloud provider" ([legal-and-compliance](https://code.claude.com/docs/en/legal-and-compliance)).
- In the Claude Code product context the docs name it as the expected model: "Each end user must authenticate with their own Anthropic API key … That usage is billed directly to the end user under their own agreement with Anthropic".
- The Consumer Terms exempt API-key access from the ban on automated access ("Except when you are accessing our Services via an Anthropic API Key").

**Things to handle:**
- **The user signs up for the Commercial Terms, not the Consumer Terms.** The Commercial Terms say "Services under these Terms are not for consumer use", and a Claude Pro subscription does not include API credit. Asking students to open a Console account and add billing is real friction.
- **Key handling.** Anthropic's [API key best practices](https://support.claude.com/en/articles/9767949-api-key-best-practices-keeping-your-keys-safe-and-secure) say: "when you upload your API key to third-party tools or platforms … you are giving the developer of that tool access to your Claude Console account. If you don't trust their reputation, don't trust them with your API key." The official TypeScript SDK disables browser use by default "to avoid exposing your secret API credentials", unless you set `dangerouslyAllowBrowser` ([anthropic-sdk-typescript README](https://github.com/anthropics/anthropic-sdk-typescript)). Keeping the key on the user's device and never on Harsh's server is the cleanest shape.
- **Unclear:** the Consumer Terms line "You may not share your … Anthropic API key … with anyone else" could be read against a hosted BYOK app that sends keys to Harsh's server. API keys are governed by the Commercial Terms, which only say "Customer is responsible for all activity under its account". A local-only design avoids the question.

---

## Path 5: hosted app that pays for the API itself

**Verdict: allowed. This is the case the Commercial Terms describe.**

> "A.1. Overview. Subject to these Terms, Anthropic gives Customer permission to use the Services, including to power products and services Customer makes available to its own customers and end users ("Users")." ([commercial-terms](https://www.anthropic.com/legal/commercial-terms))

**Duties that come with it (same source):**
- "D.2 … Customer and its Users may only use the Services in compliance with these Terms, including (a) the Usage Policy".
- "D.3 … Customer acknowledges, and must notify its Users, that factual assertions in Outputs should not be relied upon without independently checking their accuracy".
- "D.4 … Customer may not and must not attempt to (a) access the Services to build a competing product or service, including to train competing AI models or resell the Services except as expressly approved by Anthropic". A study reader built on top of the model is a product powered by the Services, as A.1 describes, not resale of raw access. Charging a markup on pass-through tokens would be closer to resale.
- The Usage Policy duties listed above apply: AI disclosure, and the minors guidelines if under-18s use it. If Harsh uses the Agent SDK, the branding rules apply too. Cost is out of scope here; see ticket 04.

---

## Path 6: Claude Code plugin or mod distributed to others

**Verdict: allowed to distribute. Model use bills to each user's own credentials, so this is a sanctioned way to "run on the user's plan" inside Anthropic's own client.**

- "Both calls use the session's credentials, so they bill to the user's plan, API key, or cloud provider." ([mods/api](https://code.claude.com/docs/en/plugins/mods/api)). The mods overview lists this among what a mod can do: "**Spend your usage**: call a model on your plan or API key" ([mods/overview](https://code.claude.com/docs/en/plugins/mods/overview)).
- Distribution ([plugins/publish](https://code.claude.com/docs/en/plugins/publish)) has two routes:
  - Your own marketplace: "Once the file is in the repository, the plugin is published, with no submission form."
  - Anthropic's directory: "Submitting requires a paid claude.ai plan", with review against the [Software Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy) and the [Software Directory Terms](https://support.claude.com/en/articles/13145338-anthropic-software-directory-terms).
- The directory forbids ads ("Software that serves advertisements, sponsored content, paid product placements…"), requires a privacy policy if the plugin collects data, and requires "a standard testing account with sample data". The Directory Terms forbid implying "partnership with, sponsorship by, or endorsement by Anthropic".
- Every user needs Claude Code, and mods run in the CLI, the Desktop Code tab and VS Code. Ticket 01 covers what a mod can show.
- **Unclear:** no source addresses selling a plugin. A free plugin is the clear case.

---

## Open questions to put to Anthropic

1. Does a free local desktop or web app that drives the user's own unmodified `claude` binary, signed in with their own Pro or Max plan, count as a third-party product "using the Agent SDK" that must use API keys? Does the T3 Code pattern have approval?
2. Does the 12 Nov 2026 Usage Policy clause "services that route requests through consumer subscriptions" cover a local-only app like that?
3. May a published artifact that uses `sample` be part of a paid offering, for example premium content around a free artifact?
4. Can Free-plan viewers use `sample` in new-style artifacts?

## Sources

All retrieved 2026-10-16.

- Anthropic Consumer Terms of Service, effective 8 Oct 2025: https://www.anthropic.com/legal/consumer-terms
- Anthropic Commercial Terms of Service, effective 17 Jun 2025: https://www.anthropic.com/legal/commercial-terms
- Usage Policy, current version effective 15 Sep 2025: https://www.anthropic.com/legal/archive/22742366-2ef0-4c7a-a833-6523f10d3944
- Usage Policy, posted version effective 12 Nov 2026: https://www.anthropic.com/legal/aup
- Claude Code, Legal and compliance: https://code.claude.com/docs/en/legal-and-compliance
- Claude Code, Authentication: https://code.claude.com/docs/en/authentication
- Claude Code, Run programmatically (headless / `claude -p`): https://code.claude.com/docs/en/headless
- Agent SDK overview: https://code.claude.com/docs/en/agent-sdk/overview (redirects from docs.claude.com and platform.claude.com)
- Agent SDK quickstart: https://code.claude.com/docs/en/agent-sdk/quickstart
- Agent SDK TypeScript reference: https://code.claude.com/docs/en/agent-sdk/typescript
- Claude Code artifacts: https://code.claude.com/docs/en/artifacts
- Support, What are artifacts and how do I use them?: https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them
- Support, Share artifacts: https://support.claude.com/en/articles/9547008-share-artifacts
- artifact-capabilities skill, runtime contract 0.2.67, `sample.d.ts` (bundled with Claude Code 2.1.280; no public URL)
- Claude Code plugins, Publish and distribute: https://code.claude.com/docs/en/plugins/publish
- Claude Code mods overview: https://code.claude.com/docs/en/plugins/mods/overview
- Claude Code mods API: https://code.claude.com/docs/en/plugins/mods/api
- Anthropic Software Directory Policy, 15 Apr 2026: https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy
- Anthropic Software Directory Terms, 16 Mar 2026: https://support.claude.com/en/articles/13145338-anthropic-software-directory-terms
- Guidelines for organizations serving minors: https://support.claude.com/en/articles/9307344-responsible-use-of-anthropic-s-models-guidelines-for-organizations-serving-minors
- API key best practices: https://support.claude.com/en/articles/9767949-api-key-best-practices-keeping-your-keys-safe-and-secure
- anthropic-sdk-typescript README: https://github.com/anthropics/anthropic-sdk-typescript
- pingdotgg/t3code at `e58a4857`: https://github.com/pingdotgg/t3code (README, `docs/user/providers-claude.md`, `apps/server/package.json`, `apps/server/src/provider/Drivers/ClaudeExecutable.ts`)
