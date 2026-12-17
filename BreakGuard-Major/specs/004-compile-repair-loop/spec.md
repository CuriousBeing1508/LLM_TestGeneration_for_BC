# 004 Compile-repair loop

## Request
Add a feedback loop that fixes compilation failures of the generated tests.

## Scope
- The loop repairs **compilation failures only**.
- **Execution is a separate phase.** It runs only for a test that compiled, at whichever
  attempt that happened. Execution failures on PRE are recorded and not repaired.
- Flow for each test:
  1. attempt 0 = original LLM output → compile against PRE
  2. if it fails: build the repair prompt (current test, filtered javac
     `[ERROR] File.java:[line,col] ...` lines, original context) → same model → recompile
  3. stop when it compiles or after *k* attempts
  4. if it compiled: execute on PRE; if that passes: execute on BREAKING
- The repair prompt only uses compile output from PRE. The model never sees anything from
  the BREAKING version.

## Guardrails
- Record the `@Test` count and assertion count for every attempt. Flag repairs that drop
  tests or assertions, or reduce them to trivial ones such as `assertTrue(true)`.
- Record why an error is still there: the same error again, a new error, or a dependency
  that is missing from the project.

## Metrics enabled
- compile@0 vs compile@k, and the BC-detection gain from repair. Attempt 0 is the
  unrepaired baseline.

## Open questions
- Value of *k* (proposed: 3).
- Which models: all three, or one first to estimate cost.

## Decisions
- 2026-12-17: Compilation repair only. Execution stays a separate phase that runs only
  after a successful compile.
