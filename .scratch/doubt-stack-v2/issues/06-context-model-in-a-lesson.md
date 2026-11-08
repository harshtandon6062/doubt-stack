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
