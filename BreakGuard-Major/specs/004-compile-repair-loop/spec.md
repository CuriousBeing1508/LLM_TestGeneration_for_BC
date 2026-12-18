# 004 Repair loop (compilation and execution)

## Request
Add a feedback loop that fixes failures of the generated tests: compilation failures in the
compile phase, and execution failures in the execution phase.

## Scope
- **Compile phase:** compile the test against PRE. If it fails, repair and recompile, for at
  most *k* = 1 repair attempt.
- **Execution phase:** a separate phase. It runs only for a test that compiled. It always
  compiles the test again before running it, as the existing pipeline already does. If the
  test fails on PRE, repair and rerun, for at most *k* = 1 repair attempt.
- Flow for each test:
  1. attempt 0 = original LLM output → compile against PRE
  2. if it fails: build the compile-repair prompt (current test, filtered javac
     `[ERROR] File.java:[line,col] ...` lines, original context) → same model → recompile
  3. stop when it compiles or after *k* attempts
  4. if it compiled: execute on PRE once (recompile, then run), with a 10-minute limit
  5. if execution fails: build the execution-repair prompt (current test, failing
     assertion / exception and stack trace from PRE, original context) → same model →
     recompile and rerun
  6. stop when it passes on PRE or after *k* attempts
  7. if it passed on PRE (a valid test): execute on BREAKING once, with no repair
- Repair only ever uses output from PRE, both compile and execution. The model never sees
  anything from the BREAKING version.
- The test is generated from the original prompt **once** (attempt 0, spec 003). Each repair
  sends the model its current test plus the error, and the model returns a new, complete,
  fixed version of the test (attempt 1). Comparing attempt 0 with attempt 1 shows whether
  the feedback/repair loop helps.

## Flaky tests
Flaky-test filtering (running each execution 3 times) is a separate step, done after this
run and not part of it. See spec 007.

## Guardrails
- Record the `@Test` count and assertion count for every attempt. Flag repairs that drop
  tests or assertions, or reduce them to trivial ones such as `assertTrue(true)`. This matters
  most for execution repair, where the easiest way to "pass" is to weaken the assertion.
- Record why a failure is still there: the same error again, a new error, or a dependency
  that is missing from the project.

## Metrics enabled
- compile@0 vs compile@k, pass-pre@0 vs pass-pre@k, and the BC-detection gain from each
  kind of repair. Attempt 0 is the unrepaired baseline.

## Decisions
- 2026-12-17: Compilation repair only. Execution stays a separate phase that runs only
  after a successful compile.
- 2026-12-17: Replaces the decision above. Both compilation and execution failures are
  repaired, each at its own stage. The execution phase always recompiles the test before
  running it.
- 2026-12-17: *k* = 1 for both phases: one compile-repair attempt and one execution-repair
  attempt, each with feedback. More attempts may be tried later.
- 2026-12-17: Each model, and within it each context variant (minimal, method, class), is
  generated and executed as its own separate run, with its own results folder
  `<model>/<context>/`, so results stay separate and clean. Order of the first execution:
  1. Claude (`claude-opus-5-5`, same steps as the other models, spec 003)
  2. GPT-4o
  3. Qwen3-Coder 480b
  4. GPT-OSS 120b
