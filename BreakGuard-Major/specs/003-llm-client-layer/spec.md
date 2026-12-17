# 003 LLM client layer

## Motivation
The LLM calls live in `PromptingLLM/*.py`, with hardcoded paths and a `START_IDX` / `END_IDX`
setting, and nothing connects them to the pipeline. The repair loop needs to call the model
from inside the pipeline.

## Scope
- Add one `LLMClient` interface with backends for gpt4o, gpt-oss-120b and qwen3-480b.
- Log every call: model, prompt, response, input and output tokens, latency.
  This also gives the RQ4 cost analysis token counts per attempt.
- Use temperature 0 for repair calls.

## Out of scope
- Changing the zero-shot prompts used in the paper.
