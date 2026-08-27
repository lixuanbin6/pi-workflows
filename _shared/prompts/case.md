---
description: Draft a delivery case from the current feature branch diff
---

Generate a delivery-case draft from the current feature branch. Do not push, create MR, or modify external systems.

```bash
git status --short --branch
git log main..HEAD --oneline
git diff "${PI_MAIN_BRANCH:-main}"...HEAD --stat
git diff --check
```

Use the actual diff only. Output:

- Requirement/task identity (from current session or git log)
- Business change summary and explicit non-goals
- Affected services, APIs, database tables, MQ/Feign/Job paths
- Database migration / KPI metadata notes
- Test data and verification steps
- Regression and rollback risks
- Concise case title and acceptance checklist

Do not invent product behavior or claim a test passed without real command output.
