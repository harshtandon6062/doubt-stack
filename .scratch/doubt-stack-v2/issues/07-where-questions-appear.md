# Where questions appear: asking from anywhere, side questions, several doubts on one line

Type: prototype
Status: claimed
Map: [Doubt Stack v2](../map.md)

## Question

How should asking feel, and where should each kind of question show up on the page?

To react to with a rough prototype:
1. **Asking from anywhere.** A general question asked while three doubts deep, which can't be pinned to one passage. The working idea is one Ask button available anywhere; the question shows at the main line as an aside labelled with where it was asked from (for example "asked from 1.2.1"). How does this differ from, or replace, a Follow-up and "Continue the lesson"?
2. **Side questions** ("/btw"): the same, but unrelated to the Lesson.
3. **Several doubts on one passage.** In v1, tapping an existing mark toggles that doubt, so a second doubt needs a text selection. How does the reader see and add several?
4. **Anchoring between lines or up to a point** in an answer.

Build it throwaway, on a copy of the v1 page with the test mock (`tests/fake_claude.js`), on a `prototype/<name>` branch. Don't publish it.

## Comments

**Input from [Context model inside a Lesson](06-context-model-in-a-lesson.md) (10 Nov).** Context is settled; these are the placement questions it leaves for the prototype:
- **Asking from anywhere** (item 1) is now a **deep dive**: a new thread that starts from a point in an answer and carries the Path to it. Where it opens, and how it links back, is for the prototype. A "check my understanding" question is just a doubt or Follow-up with Full context.
- **Mode selector:** every ask box offers Path, Path + index or Full context, starting from the inherited mode, in words rather than a bare toggle. An inherited Full context is the easiest accident to miss.
- **Mode tag:** every answer shows which mode it used; Full-context answers are visibly marked, including on folded doubts' chips.
- **Several doubts on one line** (item 3): opening a doubt and adding a Follow-up are already easy; a second, separate doubt on an already-anchored line should be just as easy. Asking the same question again is a Follow-up in the existing doubt, so the tutor sees its earlier answer. No answer is regenerated in place.
- **/btw side questions** carry nothing from the Lesson; where they show is open.
- **Held doubts:** anchored and written but not sent. How they look, and how they are brought back at the end of an answer (send, edit or drop), is open.
