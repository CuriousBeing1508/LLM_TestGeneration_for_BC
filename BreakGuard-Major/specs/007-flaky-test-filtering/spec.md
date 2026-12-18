# 007 Flaky-test filtering (separate step)

**Status:** a separate step, done after the main run (spec 004). Not part of the current
execution.

## Request
Execute the tests 3 times to filter out flaky tests.

## Scope
- Every execution, on PRE and on BREAKING, is run **3 times**. Each run may take at most
  **10 minutes**; a run that reaches the limit is stopped and recorded as `timeout`.
- **PRE:** a test counts as passing only if it passes all 3 runs. If the 3 runs disagree,
  the test is marked `flaky` and filtered out: it does not count as a valid test.
- **BREAKING:** a breaking change is detected only if the test fails in all 3 runs. If the
  runs disagree, the test is marked `flaky` and filtered out.
- All 3 runs are saved (`run_1/`, `run_2/`, `run_3/`), each with its log, status, start
  time and duration. Flaky tests are reported separately in the results.
- The results of the main run are not overwritten; the 3-run results are stored next to them.

## Open questions
- Which tests it covers: only the tests that were valid on PRE and their BREAKING results
  in the main run, or every test that compiled.
