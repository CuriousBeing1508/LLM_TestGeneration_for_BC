# 002 Per-instance results

## Request
Save the results for each instance separately.

## Motivation
Each phase now writes one large JSON covering every instance, and resumes through a
`processed_instances` list. Nothing is stored per instance or per repair attempt.

## Scope
Layout:
```
<results-root>/<run-id>/<model>/<context>/<instance>/
  instance.json            # summary: #tests, compiled@0, compiled@k, passed-pre, detected-bre, tokens
  <TestName>/
    attempt_0/  Test.java  compile.log  compile.json          # original output, no repair
    attempt_1/  repair_prompt.txt  response.txt  Test.java  compile.log  compile.json
    ...
    pre_exec.json          # only if some attempt compiled
    bre_exec.json          # only if pre_exec passed
    final.json
```
- To resume, skip any test that already has `final.json`.
- `aggregate.py` rebuilds the old per-phase JSON files, so the `ResultsForRQs` notebooks
  keep working unchanged.

## Acceptance criteria
- Running `aggregate.py` on a run of the original pipeline (no repair) gives the same
  output as that pipeline's own phase JSON.
