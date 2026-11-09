# Context model inside a Lesson: what the tutor is sent for each kind of question

Type: grilling
Status: claimed
Map: [Doubt Stack v2](../map.md)

## Question

For each kind of question inside one Lesson, what should the tutor be sent?

Kinds of question to cover:
- a main-line Turn
- a doubt (at any depth)
- a follow-up inside a doubt
- a general question asked while deep in a chain, about the Lesson as a whole rather than one passage
- a side question that isn't about this Lesson at all (the "/btw" idea)

For each, decide how much of the main line, the ancestor chain, sibling doubts and earlier doubts' answers go in, and whether clipping is acceptable.

Background: in v1, doubts get the last 4 main-line Turns (clipped) and their ancestor chain only, deliberately not siblings. The main line gets the questions of earlier doubts but not their answers (see `buildMainInput`, `buildDoubtInput` in `src/doubt-stack.html`). Harsh's starting idea was "doubts get all the context". Where each question *appears* is a separate ticket ([Where questions appear](07-where-questions-appear.md)). What carries across Lessons is still fog on the map.

Out of this ticket: platform-specific mechanics (sessions, caching). Decide what the tutor should know, not how it's sent.

## Comments

**Grilling in progress (9 Nov).** Settled so far:
- ~~A doubt sees the whole main line; full chain; off-chain doubts as label + anchor + questions.~~ Agreed at first, then Harsh proposed the **fork model** instead (pending confirmation): a doubt is sent the straight path from the main line down to the Turn it is anchored in, whole Turns, cut by position (not time) at every level, no off-chain doubts. Its Follow-ups continue that transcript.
- The tutor always answers a doubt on the spot, even if the point is covered elsewhere; it may add one line saying where.
- New feature idea from Harsh: **held doubts** (anchored and written, not yet sent). For the feature list and the placement prototype. A held doubt forks at its anchor whenever it is sent.

**Evidence from Harsh's v1 data (9 Nov; 6 Lessons, 208 doubts, read from the artifact db; raw data not committed):**
- Jump-backs are rare: at most 4 of 208 doubts (~2%, lower bound) were asked when content past their fork point already existed; their answers stood on their own. The one real loss: a doubt asked 5 days later could not see its parent's long walk-through Follow-up.
- Repeat struggles happen (one question asked 4 times in 35 minutes across sibling doubts and a Follow-up); two of those answers said the lesson covers it further down, so held doubts would have saved the calls.
- The biggest context failure was across Lessons: a doubt referred to global exception handling taught in an earlier FastAPI Lesson, and the tutor said it couldn't see it. Evidence for the "what carries across Lessons" fog.
- A "check my understanding" summary was posted as a new doubt on the same passage as an earlier thread: really the general-question kind.
- Median input per doubt: v1 ~2k tokens (clipped), fork ~3.8k, whole main line + off-chain questions ~12k.
- Mild focus drift seen once: a main-line answer added an unrequested section about the side questions.

**Q5 settled (9 Nov), replacing the fork-model proposal above:**
- **Default: the Path.** A doubt is sent the path from the main line to its Anchor as one conversation: whole Turns, cut by position at every level, nothing else (no index of other doubts, no clipping).
- **Full context** (the whole Lesson, every Turn and every doubt with answers, Anchor marked, question last) is a switch when asking. Its starting position is inherited from the parent doubt or the previous Turn; it is never locked. No dedicated re-ask button: a Follow-up with the switch on does the job.
- Every Turn records which context it used; full-context answers are visibly marked (survives reloads and exports).
- Tutor instructions differ by mode, and the tutor is told which mode it is in:
  - **Path:** it sees only part of the Lesson. If the question refers to something it was not given, its first line says so and suggests a Follow-up with full context; it never claims the Lesson didn't mention something.
  - **Full context:** it sees the whole Lesson. If the question refers to something not in it, its first line says plainly that it isn't in this Lesson (not "never discussed": other Lessons are still invisible).
- The index of other doubts was dropped: questions without answers can't tell the tutor what angle failed. Same-Anchor retries belong in a Follow-up, which is a placement matter.
- "Fork" is kept for the Forking-a-Lesson feature; the default context is called the Path (GLOSSARY.md).
