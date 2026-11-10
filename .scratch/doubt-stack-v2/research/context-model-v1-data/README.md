# Context model: v1 usage analysis

Scripts behind the evidence in [Context model inside a Lesson](../../issues/06-context-model-in-a-lesson.md) (10 Nov 2026: 6 Lessons, 208 doubts). **No data is committed**: the source of truth is the live v1 artifact's database, which holds Harsh's private study material. This branch is never merged.

## Getting the data

From a Claude Code session that has the `ArtifactData` tool, read the live artifact (URL in `CLAUDE.md`) into a scratch directory:

1. `list` collection `data/users/me` with `out_dir: <dir>` (Lesson metadata).
2. For each Lesson id, `list` collection `data/users/me/<id>/nodes` with `query.limit: 1000` and the same `out_dir`.

That gives `<dir>/data/users/me/<id>.json` and `<dir>/data/users/me/<id>/nodes/<nodeId>.json`, the documents `nodeDoc()` writes. Keep `<dir>` out of the repo.

## Scripts

Run each as `python3 -I <script> <dir>/data/users/me`. Sizes are characters / 4, a rough token count.

| Script | What it measures |
|---|---|
| `paths.py` | Path size per doubt vs v1's clipped context; doubts asked when content past their branch point provably existed (lower bound, from doubt timestamps) |
| `index_variants.py` | Index size for whole-Lesson, on-Path and earlier-in-outline variants, and whether each would have caught the bcrypt case |
| `similar_doubts.py` | Most similar pairs of doubts on different branches (TF-IDF over questions and Anchors), for spotting repeats |
| `missing_context.py` | Questions that refer to something elsewhere, and answers where the tutor says it can't see something |
| `show.py` | Print one Lesson's main-line questions and chosen doubts in full: `show.py <dir> <lesson id prefix> <label> [<label>…]` or `main<N>` |

`paths.py` still says "fork" in places; it was written before the default context was named the Path.
