---
name: java-sdd-review
description: Use for ${PI_PROJECT_NAME} Java feature or bug work before coding and before handoff. Apply the project SDD review gates and report P0/P1/P2 findings.
---

# HLK Java SDD Review

## Purpose

Use this skill for non-trivial changes in `${PI_PROJECT_NAME}`. It replaces the Codex-only `$java-backend-sdd-review` reference with a Pi-native checklist. It does not replace tests, compilation, CI, or human review.

## Before editing

1. Read `AGENTS.md` or `CLAUDE.md` and the applicable files under `.claude/rules/`.
2. Confirm the current worktree and branch. Feature work starts from `main`; integration target is `develop`.
3. Check CodeGraph before broad source scanning:

```bash
codegraph status --json
codegraph query "<business term or symbol>" --json --limit 20
codegraph context "<concrete task and relevant symbols>" --format markdown --max-nodes 30 --max-code 8
```

4. Trace the complete path where available:

```text
Controller → Service → Mapper/XML SQL → Feign/MQ/Job/external system
```

5. Write a short design record before implementation: behavior, affected modules, data changes, transaction boundary, idempotency, tests, and explicit non-goals.

Completion criterion: every proposed code change has a known entry point, call path, affected module, and verification method. If the graph is stale or has no result, say so and use targeted `git grep`/file reads.

## During editing

- Preserve existing behavior outside the stated requirement.
- Follow the local package/model/controller/database/MQ/job/security rules.
- Use existing types, utilities, handlers, and query patterns before adding new ones.
- Keep Java 8 compatibility; lambda-captured variables must be effectively final.
- Do not log phone numbers, identity numbers, passwords, tokens, or raw credentials.
- For writes, check transaction scope, rollback behavior, retry behavior, and idempotency.
- For Oracle SQL, check null/date/decimal semantics, `MERGE`, `GROUP BY`, pagination/count queries, and dynamic/sharded table routing.
- Check loop bodies for N+1 database or Feign calls.

## Before handoff

1. Inspect `git diff --stat` and `git diff --check`.
2. Identify the smallest affected module and run JDK 8 verification:

```bash
export JAVA_HOME=/Library/Java/JavaVirtualMachines/jdk-1.8.jdk/Contents/Home
mvn compile -pl <module> -am -q
mvn test -pl <module>
```

Run only the relevant checks when the module or test scope is known. If JDK 8 or an external service is unavailable, report that as an unverified check.

3. Review the diff against the checklist below.
4. Report findings with `file:line`, severity, impact, recommendation, and verification.

## Required review dimensions

| Severity | Check |
|---|---|
| P0 | Data loss, security bypass, production outage, destructive migration, credential exposure |
| P1 | Incorrect business behavior, broken transaction/rollback, non-idempotent retry, wrong tenant/shard, broken API contract, missing null/date/decimal semantics |
| P2 | Missing regression test, N+1 risk, maintainability issue, Java 8 incompatibility, incomplete logging/error handling |

Check at least:

- DTO/VO/entity/enum field flow and defaults
- Controller response wrapper and validation
- Service transaction boundary and exception propagation
- Mapper/XML SQL correctness and Oracle compatibility
- Tenant isolation, dynamic table names, pagination/count behavior
- Feign fallback and external-call retry semantics
- RocketMQ consumer idempotency and failure handling
- Job concurrency and repeat execution
- Test coverage for changed behavior and affected flows

## Output

```markdown
## SDD Review
- Scope: <module and symbols>
- CodeGraph status: <fresh/stale/unavailable>
- Verification: <commands and results>

### Findings
- [P0/P1/P2] `path:line` — finding; impact; recommendation.

### Open questions
- <only items that block confidence>

### Decision
- PASS / PASS WITH P2 / BLOCKED
```

Do not claim PASS when compilation, tests, or a required call path was not verified.
