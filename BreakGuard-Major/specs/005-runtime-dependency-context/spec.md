# 005 Runtime dependency context (later experiment)

**Status:** idea for a later, separate experiment. Not part of the current round.

## Request
Include runtime dependency information in the prompt, to see whether it helps the LLM
generate tests that capture breaking changes better.

## Motivation
The current prompts give the code context (minimal / method / class) and, from spec 003, the
Java version. They don't say how the updated dependency is actually used at runtime by the
client project. That may be what the model needs to write a test that hits the breaking part.

## Open questions
- What "runtime dependency information" contains, e.g. the resolved dependency tree, the
  dependency's classes and methods the client calls at runtime, or call traces from running
  the project's own tests.
- How it is collected (static analysis, Maven dependency tree, or instrumented test runs).
- Whether it is added to every context level or run as its own condition.
