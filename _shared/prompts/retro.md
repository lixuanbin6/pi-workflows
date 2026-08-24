---
description: Review current workflow run and propose human-approved improvements
---

Review the current session's `/pick`, `/pick-confirm`, `/done`, `/case`, `/bug`, and `/plan` execution. Do not modify workspace files, source code, Yunxiao, Git, or Tencent Docs.

Find repeated failures, missing inputs, user corrections, guessed fields, unnecessary steps, and checks that did not produce evidence. Propose only small changes:

- Observed problem and evidence
- One candidate file to change (prompt/skill/script)
- Minimal proposed wording or step
- Risk of changing it
- Whether a team decision is required

Do not infer a trend from one failure. Output a review proposal only.
