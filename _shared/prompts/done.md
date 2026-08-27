---
description: JDK 8 compile + SDD review + handoff checklist, no push/MR
---

Run the local handoff gate for the current `${PI_PROJECT_NAME}` feature worktree.

1. Confirm worktree and branch:

```bash
git status --short --branch
git diff --check
git diff --stat
```

2. Identify changed service modules from the diff. Load `/skill:java-sdd-review`.

3. JDK 8 compile + test:

```bash
export JAVA_HOME="${PI_JDK_HOME:-/Library/Java/JavaVirtualMachines/jdk-1.8.jdk/Contents/Home}"
export PATH="$JAVA_HOME/bin:$PATH"
mvn compile -pl <changed-module> -am -q
mvn test -pl <changed-module>
```

If JDK 8, Oracle, or another external service is unavailable, report the check as blocked.

4. Output:

- Changed files and modules
- Compile/test commands and real results
- SDD findings P0/P1/P2 with `file:line`
- Remaining risks and blockers
- Human-only delivery checklist (do NOT execute):

```text
git add <explicit paths>
git commit -m "<type>: <description>"
git push -u origin <feature-branch>
glab mr create --target-branch develop --title "<title>" --description "<description>"
```

Pi must NOT execute push, MR, merge, `git add .`, `git add -A`, `git reset --hard`, or `git stash`.
