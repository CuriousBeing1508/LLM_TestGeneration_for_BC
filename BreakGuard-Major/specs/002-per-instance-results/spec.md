# 002 Per-instance results

## Request
Save the results for each instance separately.

## Motivation
Each test goes through three stages: it is compiled against PRE; only a test that compiles
is executed on PRE; only a test that compiles and passes on PRE moves on to the BREAKING stage.

In the earlier pipeline each stage writes one JSON covering every instance, with single-module
and multi-module instances in separate files, plus two merge steps that combine them. To see
everything about one instance you have to look in six files, and there is nowhere to store
repair attempts. Saving results per instance keeps all stages and attempts of one instance in
one folder.

## Scope
Layout:
```
<results-root>/<run-id>/<model>/<context>/<instance>/
  instance.json            # summary: #tests, compiled@0/@k, passed-pre@0/@k, detected-bre, tokens
  <TestName>/
    compile/
      attempt_0/  prompt.txt  response.txt  llm.json  Test.java  compile.log  compile.json   # original output, no repair
      attempt_1/  repair_prompt.txt  response.txt  llm.json  Test.java  compile.log  compile.json
      ...
    pre_exec/              # only if some compile attempt succeeded
      attempt_0/  Test.java  exec.log  exec.json              # test that compiled, no exec repair
      attempt_1/  repair_prompt.txt  response.txt  llm.json  Test.java  exec.log  exec.json
      ...
    bre_exec.json          # only if some pre_exec attempt passed; no repair
    final.json
```
- Each model and each context variant has its own folder (`<model>/<context>/`). Results of
  different models or contexts are never written to the same folder or file.
- To resume, skip any test that already has `final.json`.
- **Simple JSON, not the old format.** Every `compile.json`, `exec.json` and `bre_exec.json`
  has the same small set of fields: `stage`, `attempt`, `status`
  (`pass` | `compile_error` | `test_failure` | `flaky` | `transplant_issue` | `timeout` | `error`),
  and, once the separate flaky-test step has run, the result of each of its 3 runs (spec 007),
  `reason`, `transplant` (project root, module, test root, package), `log`, `duration_s`.
  `final.json` records the last status of each stage and the attempt it was reached at.
- Fix the problems of the earlier results:
  - no separate single-module and multi-module files, and no merge steps;
  - the transplant used is recorded with every result, so a wrong transplant can be spotted;
  - status comes from the test report, not from Maven's exit status.
- `aggregate.py` reads all instance folders of a run and writes one flat table
  (`summary.csv`, one row per test) for the RQ analysis. New notebooks that read it go in
  `BreakGuard-Major/analysis/`. The existing `ResultsForRQs` notebooks are not changed, so
  the baseline experiments keep working.

## Acceptance criteria
- Every test in a run has a `final.json`, and `summary.csv` has one row per test.
