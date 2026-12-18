# CLAUDE.md

Rules for any agent working in this repository.

## Git
- **Never commit or push.** When a change is ready, ask the owner to review it. The owner
  decides what gets committed and pushed to the repository.
- Major-revision work happens on the `MajorRevision` branch.

## Workspace
- **Nothing is deleted.** `BreakGuard-Minimal`, `BreakGuard-Method`, `BreakGuard-Class`,
  `NewExpAfterCanary/` and `canaryTest/` stay as they are. They hold the baseline results
  and are needed to replicate the baseline study.
- All new work goes in `BreakGuard-Major/`.
- The existing `ResultsForRQs` notebooks are not changed. New analysis notebooks go in
  `BreakGuard-Major/analysis/`.

## Spec-driven workflow
- Each change has a spec in `BreakGuard-Major/specs/<ID>-<name>/spec.md`. Read
  `BreakGuard-Major/specs/README.md` first.

## Pipeline rules
- The feedback loop repairs both compilation and execution failures, each at its own
  stage: compilation failures in the compile phase, execution failures in the execution phase.
- Execution is a separate phase. It runs only for a test that compiled. The execution phase
  always compiles the test again before running it, as the existing pipeline already does.
- Repair uses only output from the PRE version, both compile and execution. The model never
  sees anything from the BREAKING version.
- Attempt 0 is always the original LLM output with no repair, kept as the baseline.
- Results are saved per instance and per attempt. See spec 002.
- Each model and each context variant (minimal, method, class) is run separately, with its
  own results folder `<model>/<context>/`. Never mix models or contexts in one run or folder.
- Every test execution has a 10-minute limit. Every run is recorded: its status, log,
  start time and duration, including timeouts and failures.
