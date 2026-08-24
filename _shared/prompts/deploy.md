---
description: Jenkins deploy checklist and verification for the current feature branch
---

Output a Jenkins deployment checklist for the current feature branch. Do not trigger Jenkins directly unless the user explicitly asks.

1. Identify the changed modules:

```bash
git diff main...HEAD --name-only | grep -oP '^service-[^/]+' | sort -u
```

2. Output deployment checklist:

```markdown
## Jenkins Deploy Checklist

### Modules to deploy
- <module1>
- <module2>

### Pre-deploy verification
- [ ] `mvn compile -pl <module> -am -q` passes on JDK 8
- [ ] No `main` or `develop` branch contamination in the diff
- [ ] Database migration scripts identified and reviewed

### Deploy steps (Jenkins UI)
1. Open Jenkins: https://auto.meiguanjia.net/jenkins
2. Select the job for each changed module
3. Deploy the feature branch to dev environment
4. Verify health check after deploy

### Post-deploy verification
- [ ] API responds on dev environment
- [ ] No new errors in logs
- [ ] Core smoke test passes

### Rollback
- Re-deploy previous `develop` build via Jenkins
```

If Jenkins API access is configured, report the job names but do not trigger builds without explicit user instruction.
