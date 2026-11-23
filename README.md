# Convoke

> 🚧 **Work in progress.** Convoke is under active development. Expect missing features, breaking changes and rough edges. The [status](#status) section shows what works today.

Convoke is a personal AI assistant that runs on your own machine. It is written by hand in Python. It is built so that **the AI provider can be swapped**: run a local model through [Ollama](https://ollama.com) so your data never leaves your computer, or (planned) switch to a hosted model with one setting.

## Why

AI assistants often give answers that are badly formatted, have no sources, or are wrong, and they defend wrong answers when challenged. Convoke aims to be an assistant that:

- **formats answers clearly**, so they are easy to read and act on;
- **cites its sources**, linking each answer to the notes it came from;
- **admits when it's wrong**, instead of insisting on an incorrect answer;
- **does real work**, managing your tasks by calling an API instead of just talking about them.

## Swappable AI providers

The rest of Convoke never talks to an AI vendor directly. It talks to one small interface, `ChatModel`, using Convoke's own types (`Message`, `ModelReply`, `ToolCall`). Each provider gets an **adapter** that translates between those types and the vendor's SDK.

```mermaid
flowchart LR
    App["Convoke<br/>(agent, tools, notes)"] --> CM["ChatModel interface"]
    CM --> O["OllamaModel<br/>(local)"]
    CM -.-> OA["OpenAI adapter<br/>(planned)"]
    CM -.-> AN["Anthropic adapter<br/>(planned)"]
    CM --> F["FakeModel<br/>(tests)"]
```

Which adapter runs is decided by the `CONVOKE_MODEL_PROVIDER` setting, so switching providers is a configuration change, not a code change. A test (`tests/test_provider_boundary.py`) enforces this design: it fails if any file other than an adapter imports a provider SDK.

## Status

| Area | State |
| --- | --- |
| Project setup (uv, pytest, ruff) | ✅ Done |
| Provider-neutral types and the `ChatModel` interface | ✅ Done |
| Ollama adapter | ✅ Done |
| `FakeModel` for tests (scripted replies) | ✅ Done |
| Settings from environment variables | ✅ Done |
| Tasks API (FastAPI + SQLite) | 🔜 Planned |
| Tools and the agent loop | 🔜 Planned |
| Terminal chat (`convoke chat`) | 🔜 Planned |
| Search your notes, with citations | 🔜 Planned |
| Evaluations and guardrails | 🔜 Planned |
| More providers (OpenAI, Anthropic, …) | 🔜 Planned |
| Integrations (web chat, MCP server) | 🔜 Planned |

## Getting started

**Requirements:** Python 3.12+, [uv](https://docs.astral.sh/uv/), and [Ollama](https://ollama.com) if you want to talk to a real model.

```bash
git clone https://github.com/jjpb/convoke.git
cd convoke
uv sync               # create the virtual environment and install dependencies
uv run pytest         # run the tests (no model needed)
```

To use a local model, install Ollama and pull a model:

```bash
ollama pull qwen3
```

## Configuration

Convoke reads its settings from environment variables. `.env.example` lists all of them with placeholder values. Copy it to `.env`, which git ignores, and load it into your shell:

```bash
cp .env.example .env
set -a; source .env; set +a
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `CONVOKE_MODEL_PROVIDER` | `ollama` | Which adapter to use |
| `CONVOKE_MODEL` | `qwen3` | Model name passed to the provider |
| `CONVOKE_TEMPERATURE` | `0` | Sampling temperature |
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama is running |

The other variables in `.env.example` belong to features that aren't built yet.

## Adding a provider

1. Write an adapter in `src/convoke/ml/models/` with a `send_message(instruction, messages) -> ModelReply` method. Only this file may import the vendor's SDK.
2. Add a branch for it in `src/convoke/models/factory.py`.
3. Add the file to `ADAPTERS` in `tests/test_provider_boundary.py`.
4. Test the translation code (your types to the vendor's format and back) without calling the real service, as `tests/test_ollama_model.py` does.

## Project layout

```
src/convoke/
├── settings.py          # settings loaded from environment variables
├── models/              # provider-neutral types + the adapter factory
│   ├── message.py
│   ├── model_reply.py
│   ├── tool_call.py
│   └── factory.py
└── ml/models/           # the ChatModel interface and its adapters
    ├── chat_model.py
    ├── ollama_model.py
    └── fake_model.py
tests/                   # pytest suite
```

## Development

```bash
uv run pytest         # tests
uv run ruff check     # lint
uv run ruff format    # format
```
