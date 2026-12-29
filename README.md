# Explain3D: Multi-Agent Research System and 3D AI Tutor

A local app that teaches AI topics with interactive 3D videos. At its core is a real multi-agent team that answers questions only from the official documentation of Anthropic, OpenAI and Google Gemini, with a source for each fact.

Built with AI-assisted development.

## The agent team (`agents.py`)

```mermaid
flowchart LR
  Q[Question] --> S[Supervisor]
  S --> R1[Researcher: Anthropic]
  S --> R2[Researcher: OpenAI]
  S --> R3[Researcher: Gemini]
  R1 --> W[Writer]
  R2 --> W
  R3 --> W
  W --> C[Checker]
  C -- problems, at most 2 times --> W
  C --> H[Human approval]
  H --> F[Saved answer with sources]
```

- **Orchestration:** LangGraph `StateGraph`. Researchers run in parallel with `Send`.
- **Stopping rules:** at most 3 searches for each researcher and 2 corrections by the checker.
- **Human in the loop:** the graph stops with `interrupt`, is stored in SQLite, and can continue in a new process.
- **Reliability:** retries for network errors, and fallback across Gemini, OpenRouter, Groq and Ollama.
- **Observability:** each step writes an event with model, tokens, latency and tool calls.

One traced run: 6 model calls, 3 searches, 3,646 tokens, 7.7 seconds until approval. The parallel research step needed 1.3 seconds. One after the other, the three researchers would have needed 3.5 seconds.

## The knowledge base (`kb.py`)

- 600+ official documentation pages in 14,800+ chunks, built on your computer at the first start.
- Hybrid search: Chroma vectors and SQLite full-text search, ranked together. Redis caches results.
- Available as an **MCP server** over HTTP and stdio.

## Main files

| File | Job |
|---|---|
| `agents.py`, `team.py` | the agent team and its runner |
| `kb.py` | knowledge base and MCP server |
| `brain.py` | LLM calls and fallbacks |
| `server.py`, `static/` | the app, the player and the live labs |
| `engine.py`, `motion.py`, `journey.py` | 3D scenes with Blender (`bpy`) |
| `tests/` | automated tests |

## Start (Windows)

1. Double-click `start.bat`. The first start installs what it needs (about 900 MB).
2. Open http://127.0.0.1:8799 and add your own free Gemini key in Settings.

Tests: `python -m pytest tests`. More details: `GUIDE.txt`.

Icons: [Tabler Icons](https://tabler.io/icons), MIT licence.
