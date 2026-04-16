# Station Troubleshooter

Prototype backend for an LLM-assisted troubleshooting workflow for a large-scale station.

This repository provides:
- document ingestion and normalization
- procedure extraction and retrieval
- deterministic fault-to-procedure matching
- time-aware troubleshooting ranking
- confidence and escalation behavior
- Ollama-backed local LLM hooks for bounded normalization and rationale
- an OpenAI-compatible FastAPI layer for Open WebUI demos

## Quick Start

1. Install dependencies with `uv sync`.
2. Ensure Ollama is installed and `gemma4:e4b` is available locally if you want LLM-backed normalization and rationale.
3. Run tests with `uv run pytest`.
4. Run the backend with `uv run station-api`.
5. Connect Open WebUI to `http://localhost:8000/v1`.

## Developer Commands

- `uv run station-dev ingest data/demo`
- `uv run station-dev query "Cooling alarm triggered near pump bank A"`
- `uv run station-dev eval`
- `uv run station-api`

## Demo Data

The repo includes a small synthetic station corpus under `data/demo/`. It is intended for development, testing, and demo hardening only.

## Ollama

The backend uses Ollama as the default local LLM provider for bounded tasks only:
- fault normalization hints
- short grounded rationale generation

If Ollama is unavailable, the backend falls back to deterministic behavior and the demo remains usable.
# LLM_Final_proj_Group5
