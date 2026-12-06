# Local Ollama

A three-command CLI for running a prompt against Ollama. It starts a managed loopback server on demand and reuses it until you clean up. The included Codex skill teaches Codex how to call it from a shell. The [repository reasoning trial](docs/repo-reasoning.md) shows where three tested models made mistakes and how those results informed the skill.

## Install

Requires Python 3.11+ and Ollama on macOS or Linux, with at least one model installed. Run from the checkout.

```sh
mkdir -p ~/.local/bin ~/.codex/skills
ln -s "$PWD/local-ollama" ~/.local/bin/local-ollama
ln -s "$PWD/skills/local-ollama" ~/.codex/skills/local-ollama
```

Add `~/.local/bin` to your PATH. Start a new Codex session and invoke `$local-ollama` when you want it to run a local model. The CLI is also executable directly from the checkout.

## Use

```sh
local-ollama run --model qwen3:4b-instruct --prompt 'Suggest a short backup checklist.'
printf '%s\n' 'Reply with HELLO.' | local-ollama run --model qwen3:4b-instruct --prompt-file - --json
local-ollama status
local-ollama cleanup --disk --dry-run
local-ollama cleanup --disk
```

`run` accepts a prompt argument, a UTF-8 file, or stdin. Each invocation sends one prompt and returns the model response. The default request timeout is 120 seconds after server startup. Override it with `--timeout`. The model stays warm for up to five minutes after use, with one active model and request at a time. Managed requests use a 4,096-token context. Keep prompts and expected answers within that window. [Ollama local settings](https://docs.ollama.com/faq)

`status` reports the managed process, loaded models, runtime file size, and free disk space. Run any command with `--json` to receive one JSON object. Success has `ok: true` and exits 0. Runtime errors have `ok: false`, an `error.code` and message, and exit 1. Command-line syntax errors use argparse's exit code 2. An overlapping command returns `busy`. [Ollama generation and status endpoints](https://docs.ollama.com/api/generate) · [Loaded models](https://docs.ollama.com/api/ps)

`cleanup` stops this CLI's managed server and its model runner, releasing their memory. `--disk` also removes the managed log and temporary directory. `--dry-run` previews without changing the process or files. Installed model weights remain available for the next run. To free space occupied by weights, use Ollama's own removal command with an explicit model name.

## Configuration

By default the CLI uses Ollama's local model directory, `~/.ollama/models`. For a separate model store, set `LOCAL_OLLAMA_MODELS` or put the absolute path on one line in `~/.config/local-ollama/models-dir`. Resolution order is `LOCAL_OLLAMA_MODELS`, the config file, `OLLAMA_MODELS`, then the default path. The CLI sends prompts over loopback, with Ollama cloud features disabled, and requires the requested model to be installed.

Managed process state, logs, and temporary files live under `~/.local/state/local-ollama`. Set `LOCAL_OLLAMA_STATE_DIR` to isolate a separate instance. The default config and state locations respect `XDG_CONFIG_HOME` and `XDG_STATE_HOME` respectively.

## Test

```sh
python3 -m unittest discover -s tests -v
```
