# 001 Unify the pipeline

## Request
Make the project easy to run. Clean up the workspace by doing the new work in one folder,
`BreakGuard-Major`, without discarding anything.

## Motivation
`BreakGuard-Minimal`, `-Method` and `-Class` contain the same code. The only real
differences are two constants in `config.py`; the rest is wording in log messages.
Any new feature, including the repair loop, would otherwise have to be written three times.

## Scope
- Add `--context minimal|method|class` to `cli.py` / `run_experiment.py`. Map each context
  to its folders in `config.py`:

  | Context | LLM_OUTPUT_SUBDIR | CONTEXT_BATCH_DIRNAME |
  |---|---|---|
  | minimal | Exp3LLMOutput | Exp3BatchResults |
  | method  | Exp6LLMOutput | Exp6BatchResults |
  | class   | Exp7LLMOutput | Exp7BatchResults |

- Turn the phase scripts into functions that other code can call. In particular,
  `phase1_compile_pre.py` must stop reading arguments and setting shared variables when it
  is imported, and must expose a `compile_test(...)` function.
- Keep one run script per model, taking the context as an argument.

## Out of scope
- Removing or editing the three original packages.
- Changing what any phase computes.

## Acceptance criteria
- Rerunning about 5 instances per context gives the same phase JSON as the matching
  original package, apart from timestamps.

## Decisions
- 2026-12-17: Nothing is deleted. The original packages stay frozen. `BreakGuard-Major`
  is seeded from a copy of `BreakGuard-Minimal`.
