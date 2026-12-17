# BreakGuard-Major

Working pipeline for the TSE major revision. It will replace the three
per-context packages (`BreakGuard-Minimal`, `-Method`, `-Class`) with one
package that takes `--context minimal|method|class`, and it adds a
compile-repair feedback loop.

The three original packages stay unchanged as the replication package for
the submitted paper. Nothing in the repository is deleted.

**Status:** seeded from a copy of `BreakGuard-Minimal`. The planned changes
are described in [specs/](specs/) and are not implemented yet.

## Planned pipeline

1. **Generate** the test with the LLM (attempt 0, no repair).
2. **Compile** the test against PRE. If it fails, send the javac errors back
   to the same model and recompile, for at most *k* attempts.
3. **Execute** the test against PRE. This only runs for tests that compiled.
   Execution failures are recorded and not repaired.
4. **Execute** the tests that passed on PRE against BREAKING.

Results are saved per instance and per attempt. See
[specs/002-per-instance-results](specs/002-per-instance-results/spec.md).

Until spec 001 is done, the usage instructions of `BreakGuard-Minimal`
apply. Its README is kept at [README-Minimal.md](README-Minimal.md).
