---
description: Analyze a Yunxiao requirement and prepare backend task decomposition and a feature worktree plan
argument-hint: "<requirement-id> [pdr-url]"
---

Analyze requirement `$1` for `${PI_PROJECT_NAME}`. This command is **read-only preview**. Do not create Yunxiao work items, create a worktree, edit source code, push, or create an MR. To execute a reviewed draft, use `/pick-confirm <requirement-id> <version> <feature> <author>` explicitly.

## Stage 1: repository safety

Run:

```bash
git status --short --branch
git worktree list --porcelain
codegraph status --json
```

Stop if the current repository has unrelated uncommitted changes that would make the analysis ambiguous. Do not clean, stash, reset, or overwrite anything.

## Stage 2: requirement and PDR

- Use the project read-only adapter, which inherits Hermes credentials through the user-level Pi launcher:

```bash
python3 "$HLK_PI_WORKSPACE/scripts/yunxiao_read.py" search "$1" --scope auto --category Req --details
```

- Never print the token and never guess an endpoint or response field. Do not replace this read adapter with an MCP write tool.
- If the second argument `$2` is a `https://docs.qq.com/...` URL, use it as the explicit PDR source. Otherwise extract the Tencent Docs PDR URL from the actual requirement data. If it is missing or there are multiple candidates, report that and stop the PDR-dependent analysis.
- Tencent Docs access is read-only. Use `https://docs.qq.com/openapi/mcp` with the `Authorization` header from `TENCENT_DOCS_TOKEN`. If the MCP adapter is not installed/configured, report `PDR_UNAVAILABLE` and continue only with explicitly available requirement text.
- A PDR document may contain multiple requirement sections. Match the Yunxiao subject/serial number to the relevant section; do not treat unrelated sections as part of this requirement.

## Stage 3: CodeGraph exploration

Use the PDR's concrete business terms, API names, table names, messages, and domain objects:

```bash
codegraph query "<term>" --json --limit 20
codegraph context "<requirement plus concrete terms>" --format markdown --max-nodes 30 --max-code 8
```

Read returned source files only as needed. Trace Controller → Service → Mapper/XML SQL and Feign/MQ/Job paths. Mark each result as confirmed, not found, or needs human confirmation. Do not turn a title-based guess into an affected-module claim.

## Stage 4: backend design and task draft

Output:

1. Requirement identity and source links.
2. PDR summary, boundaries, acceptance criteria, and missing information.
3. Confirmed code links: module, symbol, file, caller/callee, SQL/table/external dependency.
4. Backend design: API/model/service/database/MQ/transaction/idempotency/test impact.
5. A proposed parent backend task.
6. Proposed child tasks. Each child must contain goal, affected module, dependency, acceptance criteria, and verification command.
7. Proposed feature branch/worktree:

```text
base: main
branch: feature/v<version>_<feature>_<author>
worktree: ../${PI_PROJECT_NAME}-<feature>
integration target: develop
```

`main` is a hard project rule for new feature worktrees. Never change the proposed base to `develop` because an earlier commit exists on `develop`. If the requirement is already partly implemented on `develop`, report the overlap and stop before worktree creation; do not invent a different base branch.

8. Explicit blockers and the exact confirmation needed before `/pick-confirm` can create Yunxiao items and the worktree.

The result is a preview. Do not execute any external write or Git worktree command.
