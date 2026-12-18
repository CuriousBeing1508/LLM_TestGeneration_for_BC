# BreakGuard-Major

Working pipeline for the TSE major revision. It will replace the three
per-context packages (`BreakGuard-Minimal`, `-Method`, `-Class`) with one
package that takes `--context minimal|method|class`, and it adds a repair
feedback loop for compilation and execution failures.

The three original packages stay unchanged. They hold the baseline results
and are needed to replicate the baseline study. Nothing in the repository is
deleted.

**Status:** the code is a copy of `BreakGuard-Class`. The planned changes
are described in [specs/](specs/) and are not implemented yet.

## Planned pipeline

1. **Generate** the test with the LLM (attempt 0, no repair).
2. **Compile** the test against PRE. If it fails, send the javac errors back
   to the same model and recompile, for at most *k* attempts.
3. **Execute** the test against PRE. This only runs for tests that compiled. It
   recompiles the test before running it. If the test fails, send the failure back
   to the same model, then recompile and rerun, for at most *k* attempts.
4. **Execute** the tests that passed on PRE against BREAKING, with no repair.

Results are saved per instance and per attempt. See
[specs/002-per-instance-results](specs/002-per-instance-results/spec.md).

Until spec 001 is done, the usage instructions of `BreakGuard-Class`
apply. Its README is kept at [README-Class.md](README-Class.md).
