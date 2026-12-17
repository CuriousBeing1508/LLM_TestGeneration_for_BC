# Specs

Each change to `BreakGuard-Major` gets a spec folder, done one at a time in order.
Commits reference the spec ID, e.g. `[004] add repair prompt builder`.

Each `spec.md` has these sections: **Request** (in the author's words), **Motivation**,
**Scope / Out of scope**, **Acceptance criteria**, **Open questions**, and
**Decisions** (filled in as the work goes).

| ID | Title | Status |
|---|---|---|
| 001 | [Unify the pipeline](001-unify-pipeline/spec.md) | planned |
| 002 | [Per-instance results](002-per-instance-results/spec.md) | planned |
| 003 | [LLM client layer](003-llm-client-layer/spec.md) | planned |
| 004 | [Compile-repair loop](004-compile-repair-loop/spec.md) | planned |

## Rules that apply to every spec

- Nothing is deleted. `BreakGuard-Minimal`, `-Method` and `-Class`, `NewExpAfterCanary/`
  and `canaryTest/` stay as they are, as the replication package for the submitted paper.
- New work goes in `BreakGuard-Major/` on the `MajorRevision` branch.
- The submitted results must stay reproducible from `main` (commit `48f42cf`).
