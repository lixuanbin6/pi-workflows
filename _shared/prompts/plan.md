---
description: Generate a task plan for a requirement, then dispatch sub-agents via bash for parallel implementation
argument-hint: "<requirement-description>"
---

Generate a development plan for: $1

## Steps

1. Read the codebase (CodeGraph CLI + read tool) to identify exact files and existing patterns.
2. Output a plan table.
3. Ask the user: "Run this plan with sub-agents? (y/n)"

## Plan format

```markdown
## Plan: <title>

### Tasks

| # | Task | Files | Sub-agent prompt | Parallel? |
|---|------|-------|-----------------|-----------|
| 1 | <task> | <files> | <self-contained prompt> | yes/no |
| 2 | ... | ... | ... | ... |

### Dependencies
- Task 2 depends on Task 1 (shared file: ...)
- Task 3 and Task 4 are independent (can run in parallel)

### Verification
- Compile: `export JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-1.8.jdk/Contents/Home && mvn compile -pl <module> -am -q`
```

## Dispatching sub-agents (after user confirms)

Use bash to call the sub-agent script. Each sub-agent is a separate Pi process with zero context.

### Sequential task
```bash
bash "$HLK_PI_WORKSPACE/scripts/spawn-pi-subagent.sh" "<self-contained prompt>" "read,write,edit,bash,grep,find,ls" 10 "$(pwd)"
```

### Parallel tasks (independent files only)
```bash
bash "$HLK_PI_WORKSPACE/scripts/spawn-pi-subagent.sh" "<task1 prompt>" "read,write,edit,bash,grep,find,ls" 10 "$(pwd)" > /tmp/sub-task1.log 2>&1 &
PID1=$!
bash "$HLK_PI_WORKSPACE/scripts/spawn-pi-subagent.sh" "<task2 prompt>" "read,write,edit,bash,grep,find,ls" 10 "$(pwd)" > /tmp/sub-task2.log 2>&1 &
PID2=$!
wait $PID1 $PID2
echo "=== Task 1 ===" && cat /tmp/sub-task1.log | tail -20
echo "=== Task 2 ===" && cat /tmp/sub-task2.log | tail -20
```

## Rules

- Each sub-agent prompt MUST be self-contained (file paths, patterns, constraints from AGENTS.md §八补).
- NEVER assign the same file to two parallel sub-agents.
- After all sub-agents finish, run JDK 8 compile verification and report results.
- Do not push, create MR, or merge.
