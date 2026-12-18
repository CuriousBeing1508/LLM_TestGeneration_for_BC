# 001 Unify the pipeline

## Request
Make the project easy to run. Clean up the workspace by doing the new work in one folder,
`BreakGuard-Major`, without discarding anything. Inside it, add one script that runs the
whole pipeline for each instance, step by step, so that running, rerunning and replicating
the experiment is easy to do and to follow.

## Motivation
`BreakGuard-Minimal`, `-Method` and `-Class` contain the same code. The only real
differences are two constants in `config.py`; the rest is wording in log messages.
Any new feature, including the repair loop, would otherwise have to be written three times.

## Scope
- Add `--context minimal|method|class` to `cli.py` / `run_experiment.py`. Map each context
  to its folders in `config.py`:

  | Context | LLM_OUTPUT_SUBDIR (input, existing) | CONTEXT_RESULTS_DIRNAME (output) |
  |---|---|---|
  | minimal | Exp3LLMOutput | Exp3Results |
  | method  | Exp6LLMOutput | Exp6Results |
  | class   | Exp7LLMOutput | Exp7Results |

- Turn the phase scripts into functions that other code can call. In particular,
  `phase1_compile_pre.py` must stop reading arguments and setting shared variables when it
  is imported, and must expose a `compile_test(...)` function.
- Add one entry script, `run_pipeline.py`, that runs every phase in order for each instance:
  compile → compile repair → PRE execution → execution repair → BREAKING execution.
  It takes `--model`, `--context` and an optional `--instances` list. It skips steps whose
  results already exist, so a rerun continues where the last run stopped, and `--force`
  reruns them. The three `run_<model>.sh` files are kept as thin wrappers that call it.
  (The two repair steps are added by spec 004. Until then they are skipped.)

- Merge the single-module and multi-module BREAKING scripts
  (`execute_breaking_single_module.py`, `execute_breaking_multi_module.py`) into one stage
  that handles both. Transplanting a test into the wrong place makes it fail for reasons that
  have nothing to do with the breaking change, so handle this with great care. Problems are
  fixed as they come up while running.
  - **One transplant rule per instance, used by every stage** (compile, PRE execution,
    BREAKING execution): the same module, package and project root.
  - **Read from a config file**, never passed on the command line. One entry per instance:
    project root, module (empty for single-module), test root, package.
  - **Find the correct module by iterating.** For multi-module instances, try candidate
    modules until the canary test compiles and runs there (spec 000), and record the module
    that worked in the config file. Later runs read it from there.
  - In the earlier pipeline the PRE and BREAKING transplants disagree for some instances:
    BBC118, BBC153, BBC155 (module `avans-freemarker` on PRE vs. `avans-setup` on BREAKING)
    and BBC52 (package `ids.messaging.appstore` vs. `de.fraunhofer.ids.messaging.appstore`).
    Resolve these before running.
  - The hard-coded `_infer_project_root` map in `execute_breaking_multi_module.py` is replaced
    by the config file.
  - Classify results from the test report, not from Maven's exit status (the multi-module
    script runs with `-Dmaven.test.failure.ignore=true`).

## Out of scope
- Removing or editing the three original packages.
- Changing what any phase computes.

## Decisions
- 2026-12-17: Nothing is deleted. The original packages stay frozen.
- 2026-12-17: `BreakGuard-Major` starts as a copy of `BreakGuard-Class`, the most complete
  of the three packages. Bugs found along the way are fixed in `BreakGuard-Major` as they
  come up.
