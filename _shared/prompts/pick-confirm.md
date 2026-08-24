---
description: Confirm a reviewed HLK requirement plan, create missing Yunxiao Task tree, and create a main-based feature worktree
argument-hint: "<requirement-id> <version> <feature> <author>"
---

Use this command only after the user has explicitly confirmed the `/pick` preview. This command may create Yunxiao Tasks and a local Git worktree. It never pushes, creates an MR, or merges anything.

Arguments:

- requirement: `$1`
- version: `$2` (for example `37`)
- feature: `$3` (lowercase kebab-case, for example `package-validity`)
- author: `$4` (for example `lixb`)

## 1. Re-check before writing

Run the read-only intake again:

```bash
git status --short --branch
git worktree list --porcelain
git show-ref --verify refs/heads/main
python3 "$PI_WORKSPACE/scripts/yunxiao_read.py" search "$1" --scope auto --category Req --details
```

Read the PDR and rebuild the parent/child task draft. Do not reuse an old draft blindly. If the requirement already has a parent Task or all proposed children already exist, report the existing items and stop; do not create duplicates.

## 2. Prepare the plan

Use the Pi `write` tool to write a temporary JSON plan to `/tmp/pi-pick-$1.json`:

```json
{
  "requirementId": "<internal Yunxiao requirement id>",
  "parent": {
    "subject": "<backend parent task title>",
    "assignedTo": "<Yunxiao user id>",
    "taskType": "开发任务",
    "priority": "0153d2b926b781207ce1ffb0b8",
    "description": "<Markdown design, scope, acceptance and verification>"
  },
  "children": [
    {
      "subject": "<child title>",
      "assignedTo": "<Yunxiao user id>",
      "taskType": "开发任务",
      "priority": "0153d2b926b781207ce1ffb0b8",
      "description": "<goal, dependency, acceptance and verification>"
    }
  ]
}
```

Do not include tokens or personal credentials in the plan. Do not invent an assignee; use the requirement's actual developer or stop for confirmation.

Validate without writing first:

```bash
python3 "$PI_WORKSPACE/scripts/yunxiao_write.py" --plan "/tmp/pi-pick-$1.json"
```

Only after the user confirmation that names, assignees, scope and children are correct, run the explicit write:

```bash
python3 "$PI_WORKSPACE/scripts/yunxiao_write.py" --apply --plan "/tmp/pi-pick-$1.json"
```

The script performs a duplicate-title preflight, creates the Task parent and children with `任务类型=开发任务`, and associates the parent with the requirement. If it reports `DUPLICATE_CANDIDATE`, stop.

## 3. Create the feature worktree

Only if the Task tree was newly created and the repository checks are clean:

```bash
branch="feature/v$2_$3_$4"
worktree="$(git rev-parse --show-toplevel)/../${PI_PROJECT_NAME}-$3"
test -z "$(git branch --list "$branch")"
test ! -e "$worktree"
git worktree add "$worktree" -b "$branch" main
```

`main` is mandatory as the worktree base. `develop` is only the integration target. Do not change this because the work was previously merged to `develop`; report that overlap instead.

After creation:

```bash
git -C "$worktree" status --short --branch
git -C "$worktree" log -1 --oneline
test -L "$worktree/.codegraph" || true
```

Do not initialize or mutate a shared CodeGraph index from the feature worktree. The project-level Pi resources live outside the repository and are loaded by `/Users/lixb/.local/bin/pi`.

## Output

Report the real Yunxiao IDs/serials, relation result, worktree path, branch, base commit, and any blocked step. Never claim a task or worktree exists without command output confirming it.
