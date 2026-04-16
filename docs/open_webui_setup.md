# Open WebUI Setup

This project exposes an OpenAI-compatible API so Open WebUI can be used as the demo shell.
The backend can optionally call a local Ollama instance for bounded LLM tasks.

## Backend

Run the backend:

```bash
uv run station-api
```

The backend will expose:
- `GET /v1/models`
- `POST /v1/chat/completions`

Default base URL:

```text
http://localhost:8000/v1
```

## Ollama

If you want LLM-backed normalization and rationale:

1. Install and run Ollama locally.
2. Pull the configured model tag:

```bash
ollama pull gemma4:e4b
```

3. Leave Ollama running on `http://localhost:11434`.

If Ollama is unavailable, the backend will fall back to deterministic behavior instead of failing hard.

## Open WebUI Connection

In Open WebUI:

1. Open the provider or model connection settings.
2. Add an OpenAI-compatible connection.
3. Set the base URL to `http://host.docker.internal:8000/v1` if Open WebUI runs in Docker on the same machine.
4. If Open WebUI runs natively, use `http://localhost:8000/v1`.
5. Use any placeholder API key if the UI requires one; this backend currently ignores API key validation.
6. Select model `station-troubleshooter-v1`.

## Demo Notes

- The backend expects the latest user message to contain the operator fault description.
- Inline mentions of urgency and downtime, such as `high urgency` or `20 minutes`, are parsed into internal constraints.
- Responses include citations, confidence, and escalation behavior in plain chat text.
- Open WebUI talks only to this backend; this backend talks to Ollama locally when available.
