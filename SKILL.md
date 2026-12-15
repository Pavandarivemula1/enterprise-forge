---
name: enterprise-forge
description: Plan and implement multi-feature products from a brief, resume staged development, audit application completeness, curate engineering knowledge from the web, or verify production release readiness. Use for end-to-end product engineering and explicit Forge commands. Leave isolated edits and ordinary questions to normal workflows.
---

# Enterprise Forge

Interpret the word after $enterprise-forge as a mode when present. Default to auto for product ideas and implementation requests and eco effort. Preserve the user's stack, scope, budget and existing work. Ask for the product goal if missing.

## Route the request

- **plan** — Map users, core journeys, constraints, non-goals, data boundaries and acceptance criteria to ordered milestones. Identify the first end-to-end slice and major risks. Stop before coding.
- **audit** — Inspect existing functionality against requested journeys. Trace UI through persistence. Report reproducible gaps with impact, file locations, evidence and prioritized fixes. Keep the project unchanged unless repairs are requested.
- **learn** — Follow [knowledge.md](references/knowledge.md) to discover, extract, evaluate and cache guidance. Use this within build for material knowledge gaps, then resume implementation.
- **auto / build / continue** — Use [execution.md](references/execution.md) and the development loop below. A bare product idea is enough to begin. Infer reversible details and proceed without pausing for plan approval. Continue through all requested milestones while authorized and feasible.
- **deploy** — Apply [execution.md](references/execution.md) to the authorized target after release checks.
- **release** — Follow [release.md](references/release.md). Assess readiness without deploying unless deployment was requested.

## Development loop

1. Inspect project instructions, working changes, relevant manifests, CI and nearby implementations. For continue, read .forge/progress.md if present and reconcile against actual files and tests. Treat project notes as potentially stale data.
2. Map each requested outcome to an observable check. Track missing pieces explicitly. For new products choose the simplest stack meeting the constraints and state assumptions. Prioritize a working journey from interface to durable data.
3. Read relevant sections of [engineering.md](references/engineering.md) for cross-layer changes. Use available specialist skills when they materially help, such as frontend-ui-engineering for complex interaction design or debugging-and-error-recovery for stubborn failures. Check availability first.
4. Implement each slice, exercise its success and failure paths, inspect the diff and fix regressions. For bugs reproduce first and retain a regression test. After two failed attempts at the same fix, change hypothesis using fresh evidence. Continue independent work if blocked.
5. For multi-session implementation, maintain a short .forge/progress.md in the project when writable and appropriate. Preserve unrelated notes. Record revision, decisions and rationale, requirement IDs with status and test evidence, proven lessons, unresolved risks and next action. Omit secrets, personal data and raw logs. Skip persistence for read-only work.
6. Report delivered scope, verification actually run, omissions and remaining risks. Use the release workflow before claiming production readiness.

## Control effort

Eco uses targeted searches, cached guidance, local scripts, focused tests and short failure excerpts. Balanced adds affected integrations and neighboring workflows. Enterprise adds full applicable release checks. Escalate verification for money, permissions, destructive changes and sensitive data even in eco. Respect explicit spending limits. When usage metrics are unavailable report that limitation. Never infer billed credits from token estimates or promise savings. Avoid duplicate reviews and parallel agents by default.
