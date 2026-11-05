# Could v2 be a fork of T3 Code?

Type: research
Status: open
Map: [Doubt Stack v2](../map.md)

## Question

Could Doubt Stack v2 be built by forking T3 Code (pingdotgg/t3code) and replacing its chat UI with a reading view, keeping its plumbing for talking to several AI providers?

Background: T3 Code is an open-source app that drives the agent CLIs a user already has installed (Claude Code, Codex), so each user brings their own subscription. [Is a product that runs on each user's own Claude plan allowed?](03-product-terms.md) found that it uses the Agent SDK TypeScript package pointed at the user's installed `claude` binary, and that driving the CLI this way is a grey area for a product, tightened by a Usage Policy change on 12 Nov 2026. Harsh's idea: fork it, keep the provider and session plumbing, and swap the UI.

Find out, from primary sources (the t3code repo, its license and docs, and Anthropic's terms where they apply):
1. **License and fork terms.** What license is it under, and what does a fork have to keep or publish?
2. **Architecture.** What is it built with (desktop app, local web server, frameworks)? How is the UI separated from the provider and session layer, and how much of a fork would be rewritten to get a reading view with tap-to-anchor doubts?
3. **Providers.** Which AI providers and CLIs does it support today, and how does each authenticate (subscription login, API key)? Does it stream answers?
4. **What comes for free.** Sessions and history, storage, web search through the agent's own tools, cost tracking, forking a conversation. Note anything Doubt Stack would need that it lacks, such as sending a doubt its own curated context rather than the whole conversation.
5. **Devices.** Does it run only on a computer, or is there a web or phone path (remote access, a hosted mode)?
6. **Health of the project.** How active it is, how often it changes, and how hard it would be to keep a fork in step with upstream.
7. **Terms.** Using a fork personally on Harsh's own subscription versus shipping it to others: what the 12 Nov 2026 Usage Policy change and the Agent SDK terms say for each. Build on 03's findings rather than redoing them.

Note where an answer is inferred rather than stated by a source.
