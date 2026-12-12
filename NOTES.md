# Job notes (durable)

Operational memory for the JBNSTS Question Setter job, so a fresh (stateless) run
picks up correctly.

## Last run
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
