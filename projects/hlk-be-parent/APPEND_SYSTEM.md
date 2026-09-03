# hlk-be-parent Pi Workflow

This is the team workflow for `hlk-be-parent`.

## Branch and worktree boundaries

- `main` is the production branch and the base for new feature worktrees.
- Feature branches use `feature/v<version>_<feature>_<author>`.
- Feature work is integrated into `develop`.
- Bug fixes belong in the existing feature branch/worktree that owns the related requirement. Do not create a new `fix/*` worktree unless the user explicitly asks.
- Pi never force-pushes, resets, cleans, stashes, or deletes an existing worktree. Pi may push new feature branches (`git push -u origin feature/...`) but never pushes `main`/`master` or creates an MR.
- Never use `git add .`, `git add -A`, or `git commit --no-verify`. Stage explicit paths only.

## Development gates

- Read `AGENTS.md` or `CLAUDE.md` and applicable `.claude/rules/` before editing.
- For non-trivial Java work, use `/skill:java-sdd-review` before implementation and again before handoff.
- Use the local `codegraph` CLI before broad grep/read exploration when the task needs call-flow or impact analysis.
- The project requires JDK 8; do not treat a JDK 21-only compile as verification.
- Report missing credentials, unavailable APIs, and failed checks; never infer PDR or Yunxiao data.

## AI Agent 实现防错（AGENTS.md §八补，强制）

- DB is Oracle: use `NVL()` not `ISNULL()`/`IFNULL()`; use `A."MODE"` (reserved word).
- Model paths: DTO→`*.model.entity.dto`, Req→`*.model.req`, VO→`*.model`. Never flat in `*.model`.
- API paths use snake_case (`/stored_value_person`), not slash-separated.
- PDR business口径 is the single source of truth; TYPE whitelist filters must be explicit `AND A.TYPE IN (...)`, not implicit via amount sign.
- Customer snapshot: use `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY CREATE_TS DESC, ID DESC)`, never `MAX(A.CUSTOMER)`.
- PDR endpoints must be complete: every page/popup/drill-down needs a corresponding API.
- Mapper XML: append new `<sql>`/`<select>` before `</mapper>`, never modify existing ones.
- Read existing same-type methods (e.g. `queryCardHistory`) before writing new ones.

## External side effects

- `/pick` starts with a read-only preview. Creating Yunxiao work items requires explicit confirmation after the parent task and child-task draft is shown.
- `/pick-confirm` is the explicit apply phase: duplicate-check, create missing Task parent/children, link the parent to the requirement, then create a new worktree from `main` only when the Task tree is new. Existing/overlapping work stops the flow.
- Tencent Docs access is read-only for PDR retrieval. Use `https://docs.qq.com/openapi/mcp` with the `Authorization` header from `TENCENT_DOCS_TOKEN`.
- Git remote delivery remains human-controlled: Pi may print commands, but does not execute push or MR creation.

## Memory context discipline

- `<memory-context>` blocks are background reference injected by the system. Never quote, repeat, or display them in your response. Use them silently if relevant.
