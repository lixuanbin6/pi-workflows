---
name: git-worktree-flow
description: Use when creating or selecting an ${PI_PROJECT_NAME} feature worktree or repairing a bug in an existing feature branch.
---

# HLK Worktree Rules

## Feature creation

Resolve the requirement, PDR, backend task, child tasks, and affected modules before creating a worktree. Do not derive a branch from a title alone.

The project convention is:

```bash
git worktree add ../${PI_PROJECT_NAME}-<feature> \
  -b feature/v<version>_<feature>_<author> main
```

`main` is the production branch and feature-worktree base. `develop` is the integration target; keep these roles separate.

Before creating anything, verify:

```bash
git status --short --branch
git worktree list --porcelain
git show-ref --verify refs/heads/main
git show-ref --verify refs/heads/develop
```

Stop if the target path or branch already exists, the source state is dirty, or the requirement-to-code mapping is ambiguous. Never delete, reset, clean, or overwrite an existing worktree to make the command fit.

After creation, verify the new path and branch with `git -C <worktree> status --short --branch` and `git -C <worktree> log -1 --oneline`.

## Bug repair

A bug belongs in the existing feature branch/worktree that owns its related requirement.

1. Read the Yunxiao defect and its relations.
2. Map defect → requirement → backend parent task → feature branch.
3. Compare that branch with `git worktree list --porcelain`.
4. Require an exact match before editing.
5. If there are zero or multiple candidates, stop and present candidates.

Do not create a new `fix/*` branch unless the user explicitly changes this project rule.

## CodeGraph worktree state

`.codegraph/` is local and ignored. A new worktree will not contain it automatically. Prefer a symlink to the main checkout only when the index is intentionally shared and treated as read-only in feature worktrees:

```bash
ln -s <main-checkout>/.codegraph <feature-worktree>/.codegraph
```

Do not run `codegraph index` or `codegraph sync` through a shared symlink from a feature worktree. Re-index from the main checkout after integration, or initialize an independent index when branches have diverged materially.

## Delivery boundary

Pi may prepare `git add <explicit paths>`, commit, push, and MR commands for a human. Pi does not execute push, MR creation, merge, force-push, `git add .`, `git add -A`, `git reset --hard`, `git clean`, or `git stash`.
