---
description: Locate a Yunxiao defect in its owning feature worktree and prepare a root-cause repair
argument-hint: "<defect-id>"
---

Analyze defect `$ARGUMENTS` for `${PI_PROJECT_NAME}`. Repair only in the existing feature branch/worktree that owns the related requirement. Do not create a new `fix/*` branch or worktree.

## 1. Read-only intake

Run:

```bash
git status --short --branch
git worktree list --porcelain
codegraph status --json
```

Use the project read-only adapter, which inherits Hermes credentials through the user-level Pi launcher:

```bash
python3 "$HLK_PI_WORKSPACE/scripts/yunxiao_read.py" search "$ARGUMENTS" --scope auto --category Req --details
```

Never print the token and never guess an endpoint, field, relationship, branch name, or module. Do not replace this read adapter with an MCP write tool.

Read the defect's description, reproduction steps, environment, comments, attachments, linked requirement, linked backend task, and parent task. If the relation is unavailable, report `BRANCH_MAPPING_UNRESOLVED` and stop before editing. Tencent Docs PDR access, when needed, is read-only through `https://docs.qq.com/openapi/mcp` using the `Authorization` header from `TENCENT_DOCS_TOKEN`.

## 2. Owning worktree guard

Map:

```text
defect → requirement → backend parent task → feature branch → worktree
```

Compare the resolved branch with `git worktree list --porcelain`.

- If the current worktree is not the exact owner, do not edit code.
- If one exact worktree exists, report its absolute path and ask the user to run Pi there or explicitly approve switching context.
- If zero or multiple candidates exist, list candidates and stop.
- Never repair on `main`, `develop`, or an unrelated feature branch.

## 3. Root-cause analysis

After the exact owning worktree is selected:

1. Use `codegraph query` and `codegraph context` with concrete defect terms.
2. Trace the complete call path and every caller of the suspected shared method.
3. Read relevant Java/XML/test files fully enough to verify the behavior.
4. State symptom, reproducer, root cause, affected sibling paths, minimal fix, and regression check.

Only after the user explicitly asks to implement the repair may you edit code. Before handoff, load `/skill:java-sdd-review`, run the relevant JDK 8 compile/test commands, and report results.

Default boundary: no push, MR creation, merge, or automatic Yunxiao status update.
