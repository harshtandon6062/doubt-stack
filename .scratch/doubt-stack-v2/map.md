# Doubt Stack v2

Label: wayfinder:map

## Destination

Nothing is left to decide for v2: audience (personal tool or product), platform, context model, and which features are in. The next step after this map is `/to-spec`, which collapses these decisions into a buildable plan.

## Notes

- **Domain:** a study reader on top of Claude. Vocabulary lives in [GLOSSARY.md](../../GLOSSARY.md) (Lesson, Topic, Main line, Turn, Doubt, Follow-up, Anchor, Context model). How v1 works is in [CLAUDE.md](../../CLAUDE.md) and `src/doubt-stack.html`.
- **Skills:** grilling tickets call `grilling` and `domain-modeling`; update `GLOSSARY.md` as terms settle. Prototype tickets call `prototype`; research tickets call `research`.
- **Planning only.** No v2 code on this map. Prototypes are throwaway and live on `prototype/<name>` branches.
- **v1 stays live as is.** No v1 bug fixes; v2 is coming soon. Behaviours worth keeping (like reopening where you left off) go on the v2 feature list instead.
- **Standing preferences:**
  - No deadline. A few sessions a week.
  - Phone use is nice to have, not a must. Platforms that don't run on a phone stay in the running.
  - Web search is wanted.
  - Auto-fold is an optional extra for later; folding with the buttons is the default.
  - Ideas inspired by the teach skill are dropped.
  - Grilling: ask one question at a time, not a whole round.
- **Two separate questions:** *what the tutor is sent* (context model) and *where a question appears on the page* (placement) are decided separately. They meet at one point: a general question asked deep in a chain shows at the main line but is sent the chain.

## Decisions so far

<!-- one line per resolved ticket: [title](issues/NN-slug.md): gist -->

- [How could each candidate platform do web search?](issues/05-web-search.md): every platform can; the API has the best citations ($10 per 1k searches), `claude -p` and mods use the plan, and the artifact needs each viewer to add a search connector, which also blocks public sharing.
- [What can Claude Code mods do, and on which devices?](issues/01-claude-code-mods.md): a mod can render a reading view and run full turns with web search on terminal, Desktop and VS Code, but not on the phone; there's no tap-to-anchor (links or buttons per sentence at best), storage is local and expires, and stability is unclear. Rechecked 5 Nov: unchanged, but selecting text in the fullscreen terminal then pressing a button may work for anchoring.
- [What does a typical Lesson cost on the paid API?](issues/04-api-cost.md): about $0.01 (Haiku 5.5) to $0.67 (Opus 5.5) per Lesson, or $0.21 on v1's split; $3–20 a month per daily student; doubts re-sending the lesson are 78% of input; caching helps little unless prompts are restructured.
- [How does the artifact behave on a weak phone, and what's new since contract 0.2.67?](issues/02-artifact-on-phone.md): reloads come from Android killing tabs and from republishes, and are fixable by saving state when the page is hidden; v1's DOM is heavy (build lazily); the new contract adds `sample` tools, effort and `mcp`, but still no sessions; sharing works poorly beyond Harsh's organization (view-only, no saving), and `db` holds 25k documents per artifact.
- [Is a product that runs on each user's own Claude plan allowed?](issues/03-product-terms.md): clearly allowed are a link-shared artifact (each viewer's plan pays), bring-your-own key, a hosted API app, and a Claude Code plugin or mod; driving the user's `claude` CLI the T3 way is grey, and a Usage Policy change on 12 Nov 2026 tightens it; claude.ai sign-in for an SDK app is not allowed.
- [Could v2 be a fork of T3 Code?](issues/11-fork-t3-code.md): possible (MIT, cleanly split UI and providers, 11 agent drivers) but a poor trade: there's no one-off call with custom context, it runs only on a computer, it changes daily, and shipping it to others stays grey; a small local server calling `claude -p` or the Agent SDK gives the same plumbing with far less code.
- [Personal tool, product, or personal first?](issues/08-audience.md): personal first. Harsh's experience wins, and sharing with friends on their own Claude only breaks ties; v2 runs on his Pro plan with no API key, careful with tokens but not at much cost to quality.

## Not yet specified

- **Topics and what carries across Lessons.** How a Topic groups Lessons (can a Lesson stand alone, can it move between Topics), and what one Lesson's tutor knows about the others (summaries, earlier doubts). Depends on whether Topics make the v2 feature cut.
- **Preferences.** Something like a CLAUDE.md for the tutor: how you like to be taught, what you already know. Where it lives and how it reaches the prompt depends on the platform.
- **Long Lessons.** v1 clips the context (14k characters for the current Turn, 2.5k for older ones). Whether v2 summarises, splits, or relies on platform sessions depends on the platform and the context model.
- **Forking a Lesson.** Start a new Lesson from a point in this one, carrying context. Shape depends on the platform (some have native session forks) and on Topics.
- **Revision summaries, jumping to checkpoints or the end, short question titles.** Feature ideas that are small once the platform is known; they may graduate straight into the feature-list ticket.
- **Anchors that survive a new renderer.** v1 stores an anchor as "block N, characters a–b" of the *rendered page*, and builds prompts by reading the page. If the platform changes, anchors probably need to be stored against the markdown instead.

## Out of scope

- Ideas inspired by the teach skill: dropped by Harsh.
- v1 bug fixes (reload loses your place, etc.): v2 is coming soon, so they aren't worth fixing in v1.
- A free service for students paid by Harsh or a sponsor, or a paid product: ruled out in [Personal tool, product, or personal first?](issues/08-audience.md); either would be a fresh effort.
