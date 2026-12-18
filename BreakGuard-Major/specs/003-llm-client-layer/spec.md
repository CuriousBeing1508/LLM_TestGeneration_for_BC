# 003 LLM client layer

## Request
Collect the LLM results per instance, like the execution results.

## Motivation
The LLM calls live in `PromptingLLM/*.py`, with hardcoded paths and a `START_IDX` / `END_IDX`
setting that picks a range of instances, and nothing connects them to the pipeline. Their
output is stored separately from the execution results. The repair loop needs to call the
model from inside the pipeline, and each instance's prompts, responses and token counts
should sit in the same instance folder as its execution results.

## Scope
- Generation runs per instance, chosen with the same `--instances` option as
  `run_pipeline.py`, instead of a `START_IDX` / `END_IDX` range. An instance that already has
  its generation output is skipped, so a rerun continues where it stopped.
- The generation output is saved in the instance folder from spec 002, as attempt 0 of
  each test: `compile/attempt_0/` gets `prompt.txt`, `response.txt`, `llm.json`
  (model, tokens, latency) and the extracted `Test.java`. Repair attempts store the same
  files.
- Add one `LLMClient` interface with backends for claude, gpt4o, qwen3-480b and gpt-oss-120b.
- Log every call: model, prompt, response, input and output tokens, latency.
  This also gives the RQ4 cost analysis token counts per attempt.
- Use temperature 0 for repair calls.

### Exact same models as the baseline study
Generation and repair use exactly the models and settings of the earlier experiment. Every
call records the model string it sent and the model the API reports back.

| Key | Model string in `PromptingLLM/` | Provider | Settings |
|---|---|---|---|
| gpt4o | `gpt-4o` | OpenAI | temperature 0 |
| gpt-oss-120b | `gpt-oss:120b-cloud` | Ollama Cloud | temperature 0 |
| qwen3-480b | `qwen3-coder:480b` (Exp3) / `qwen3-coder:480b-cloud` (Exp6) | Ollama Cloud | temperature 0 |
| claude (new) | `claude-opus-5-5` | Anthropic API | no temperature setting (see below) |

To check before running:
- `gpt-4o` is an alias, not a pinned snapshot. OpenAI moves it to newer snapshots, so the
  model behind it today may differ from the one used in the paper. Find the snapshot the
  earlier run used (e.g. from the `model` field saved in its responses) and pin it.
- The Qwen model string differs between Exp3 and Exp6, and there is no Qwen script for Exp7.
  Confirm which string was really used for each context.

### Claude as a fourth model
Claude goes through exactly the same steps as the other models: one generation, *k* = 1
compile repair and *k* = 1 execution repair (spec 004), with our pipeline doing all
compiling and running. It is called through the Anthropic API, not as an agent.
- `claude-opus-5-5` does not accept a `temperature` setting, so it can't run at temperature 0
  like the other models. Report this in the paper as a difference in settings.

### Regenerating the tests
- Attempt 0 is generated again for every instance; the earlier `Exp3/6/7LLMOutput` files
  are not reused.
- Each test is generated **once** per instance, model and context.
- The prompt now also gives the project's **Java version** (from spec 000), which the
  earlier prompts did not include.

## Out of scope
- Changing the prompts in any other way than adding the Java version.
