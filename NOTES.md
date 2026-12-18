# Job notes (durable)

Operational memory for the JBNSTS Question Setter job, so a fresh (stateless) run
picks up correctly.

## Last run
- **2026-12-18 — restored the 30 deleted sets and added a unified revision interface.**
  - Recovered `sets/JBNSTS_Practice_Exam_Class_X_Set_1..30.html` (1350 questions) from commit
    `5b1abe23`, the pre-reset tip. Those commits are unreachable from `main` but were still in
    GitHub's object store; their SHAs came from the repo's public push events and were fetched
    with `git fetch origin <sha>`.
  - The post-reset set (built 2026-12-12, also called "Set 1") collided with the restored
    Set 1 filename, so it was **renumbered to Set 31** — rebuilt from the permanent template
    with `__SET_NO__` = 31 (the template round-trip was first proved byte-identical to the
    original file, so only the number changed).
  - `question_history.json` **regenerated from the 31 set files** (the old file's fingerprints
    were hand-written summaries that did not reproduce from the stems, so the no-repeat check
    was leaky). Rule now: lowercase English stem, whitespace collapsed. Result: 1395 questions,
    1392 unique, 3 used twice, `last_set` = 31.
  - The old history file is kept at `archive/question_history_pre-reset_2026-12-12.json`.
  - Added `revision.html` + `tools/` (template and build script) — first as a browse/filter
    page; on the user's instruction ("revision will be similar to test") rebuilt as a **timed
    revision test** over the whole bank: choose subjects and question count, 4 min per
    question, +2/−0.5, 90% pass, result screen with weaker portions and full review. The exam
    CSS is copied from `template/JBNSTS_Exam_Template.html`, so it looks like a set paper.
  - **Next set to produce = 32.**
- 2026-12-12 — generated **Set 1** (now **Set 31**) (first set after the reset; 45 bilingual questions: 15 Mathematics,
  15 Physical Science, 15 Life Science; boards CBSE 12, ICSE 9, WBBSE 7, Maharashtra 5, UP 5,
  Tamil Nadu 4, Karnataka 3); every answer independently re-derived by script (numeric answers
  recomputed from scratch, conceptual answers checked against the marked option), 0 errors,
  0 duplicate stems or fingerprints; answer letters balanced 11/11/11/12; committed to `main`.
- `question_history.json`: `last_set` = 1, 45 fingerprints, all count 1.
- Built at the **toughest** end of the JBNSTS pattern on the user's request: multi-step
  numericals, sum-of-possible-values and "change in momentum" style traps, ordering and
  match-style reasoning, plus concept traps (60 W vs 100 W in series, HCl oxidised in the
  MnO2 reaction, AB x O blood groups, tertiary-consumer energy).
- `reference/JBNSTS_Model_Question_2026.pdf` was used only as a style/difficulty reference;
  none of its questions were copied.

## Earlier run
- **2026-12-12 — repo reset to a clean start (at the user's request).**
  - All previous set files (`sets/JBNSTS_Practice_Exam_Class_X_Set_1..30.html`) were removed.
  - `question_history.json` cleared: `last_set` = 0, `questions` = [] (previously 1350 fingerprints).
  - Git history was wiped — this is a single fresh starting commit; the old history is not
    in the repo. A zip of the old working tree was handed to the user separately.
  - Kept unchanged: `template/JBNSTS_Exam_Template.html` (the permanent format template),
    `template/README.md`, `JOB_INSTRUCTIONS.md`, `README.md`.
- **Next set to produce = 1** (`sets/` is empty).

## Pushing to this repo (important)
- The sandbox has **no credentials by default**: an anonymous `git clone` works, but
  `git push` fails with `could not read Username for 'https://github.com'`.
- A push needs a token supplied by the user for that run:
  - Fine-grained PAT with **Repository access → dipali1249/jbnsts-question-setter** and
    **Permissions → Contents: Read and write**; or
  - Classic PAT with the **`repo`** scope.
- A read-only token fails with `403 ... denied to dipali1249` / `Resource not accessible
  by personal access token`. If that happens, ask the user to grant Contents: write.
- Never store the token value in the repo or in any file — it is a secret and must be
  supplied fresh each run.

## Format rules
- Build every set by copying `template/JBNSTS_Exam_Template.html` and substituting only
  `__SET_NO__` and `__QUESTIONS_JSON__`. Do not change layout, CSS or JS.
- Question-object schema and marking/timing are in `template/README.md`.
