---
name: local-ollama
description: Run a prompt on a local Ollama model from a shell, inspect the managed server, or release its memory and clean its temporary files. Use when the user asks to delegate a prompt to a local model or manage the Ollama instance started by the local-ollama CLI.
---

# Local Ollama

Use the `local-ollama` CLI from the shell. Choose the installed model that fits the task and pass just the context it needs. Use stdin so the prompt stays out of the command arguments. Leave credentials and unrelated content out of the prompt.

```sh
local-ollama run --model qwen3:4b-instruct --prompt-file - --json <<'PROMPT'
Your task and the minimum relevant context.
PROMPT
```

## Choose a model

- `qwen3:4b-instruct` for a quick outline, checklist, or first reading of a short excerpt. Independently evaluate any threshold or arithmetic in the answer.
- `qwen3.5:4b-q4_K_M` for a second reading of a short code path with several steps. Ask what happens before and after the failure, then check the exact condition that determines the next step.
- `qwen2.5-coder:7b-instruct-q4_K_M` for a candidate patch, small expression, or a list of regression tests. Apply repository tests to the candidate and check incident explanations against the code.

Give the model the relevant branch or function, concrete inputs, and the output you want. Keep ownership of the diagnosis with Codex. For retry and recovery, trace each persisted state change. For time boundaries, evaluate concrete values just below, at, and above the cutoff. For failure and cleanup paths, reproduce the failure and inspect which writes and deletions happened. All three models made mistakes on real repository tasks in these areas.

Use the returned `response` as a draft. If the CLI reports `model_missing`, confirm a local model is available before retrying. If it reports `busy`, let the active call finish before retrying.

Use `local-ollama status --json` to inspect the managed server. Use `local-ollama cleanup` when asked to release its memory. For disk cleanup, use `local-ollama cleanup --disk --dry-run` to see what can be reclaimed and `local-ollama cleanup --disk` to remove the managed runtime files.
