# 006 Claude Code as an agent (later experiment)

**Status:** for later, once the results of the current round are in and time allows.

## Request
See how much an agent can add, with a cost comparison, compared with the fixed repair
loop of spec 004.

## Scope
- **How it runs:** through the Claude Agent SDK (`claude-agent-sdk` for Python), which runs
  Claude Code from a script. Claude Code gets the generation prompt and a working copy of
  the PRE project inside the instance's Docker image. It may compile and run the test itself,
  as many times as it decides, and it decides when it is done.
- **Model:** `claude-opus-5-5`, the same model as the Claude run of spec 003, recorded with
  every call.
- **Same rules as the pipeline:** it only ever sees PRE, never BREAKING. Its final test is
  then compiled and run on PRE by our pipeline, and only a valid test (compiles and passes
  on PRE) goes to BREAKING.
- **Recorded per instance:** the full agent transcript, every tool call (compile/run commands
  and their output), number of turns, tokens and cost, and wall-clock time, under `agent/`
  in the instance folder.
- **Comparison:** against the Claude run of spec 003 (same model, fixed *k* = 1 loop), on
  valid tests, breaking changes detected, and cost.
