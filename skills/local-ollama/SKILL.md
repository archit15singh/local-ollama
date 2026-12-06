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

Use the returned `response` as a draft. Check claims against the source and verify proposed changes with the project's normal tests. If the CLI reports `model_missing`, confirm a local model is available before retrying. If it reports `busy`, let the active call finish before retrying.

Use `local-ollama status --json` to inspect the managed server. Use `local-ollama cleanup` when asked to release its memory. For disk cleanup, use `local-ollama cleanup --disk --dry-run` to see what can be reclaimed and `local-ollama cleanup --disk` to remove the managed runtime files.
