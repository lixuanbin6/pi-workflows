---
description: Jenkins deploy checklist and verification for the current feature branch
---

Output a Jenkins deployment checklist for the current feature branch. Do not trigger Jenkins directly unless the user explicitly asks.

1. Identify the changed modules:

```bash
git diff "${PI_MAIN_BRANCH:-main}"...HEAD --name-only | awk -F/ '{print $1}' | sort -u
```

2. Output deployment checklist:

```markdown
## Jenkins Deploy Checklist

### Modules to deploy
- <module1>
- <module2>

### Pre-deploy verification
- [ ] `mvn compile -pl <module> -am -q` passes on the project JDK
- [ ] No `main` or `develop` branch contamination in the diff
- [ ] Database migration scripts identified and reviewed

### Deploy steps (Jenkins UI)
1. Open Jenkins: ${PI_JENKINS_URL:-<not-configured>}
2. Select the job for each changed module
3. Deploy the feature branch to dev environment
4. Verify all replicas run the new build (no mixed versions)

### Post-deploy verification
- [ ] API responds on dev environment
- [ ] No new errors in logs
- [ ] Core smoke test passes

### Rollback
- Re-deploy previous `${PI_DEVELOP_BRANCH:-develop}` build via Jenkins
```

If Jenkins API access is configured, report the job names but do not trigger builds without explicit user instruction.
