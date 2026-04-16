from __future__ import annotations

import json

import httpx

from station_troubleshooter.config import Settings
from station_troubleshooter.llm.base import FaultNormalizationHint, LLMClient, LLMStatus


class OllamaClient:
    def __init__(self, settings: Settings, http_client: httpx.Client | None = None) -> None:
        self.settings = settings
        self.http_client = http_client or httpx.Client(timeout=settings.ollama_timeout_seconds)

    def provider_name(self) -> str:
        return "ollama"

    def status(self) -> LLMStatus:
        try:
            response = self.http_client.get(f"{self.settings.ollama_base_url}/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
            available = any(model.get("name") == self.settings.ollama_model for model in models)
            detail = "Model available." if available else "Ollama reachable, configured model not listed."
            return LLMStatus(
                provider=self.provider_name(),
                configured_model=self.settings.ollama_model,
                available=available,
                detail=detail,
            )
        except Exception as exc:  # pragma: no cover - exercised through tests with mocks
            return LLMStatus(
                provider=self.provider_name(),
                configured_model=self.settings.ollama_model,
                available=False,
                detail=f"Ollama unavailable: {exc}",
            )

    def normalize_fault_text(self, text: str) -> FaultNormalizationHint | None:
        prompt = (
            "Normalize this operator fault report into JSON with keys "
            "normalized_text, observed_symptoms, urgency_level, max_downtime_minutes, safety_critical. "
            "Return only JSON.\n\n"
            f"Fault report: {text}"
        )
        payload = self._generate(prompt)
        if not payload:
            return None
        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError:
            return None
        symptoms = parsed.get("observed_symptoms", [])
        if not isinstance(symptoms, list):
            symptoms = []
        return FaultNormalizationHint(
            normalized_text=str(parsed.get("normalized_text") or text).strip(),
            observed_symptoms=[str(item).strip() for item in symptoms if str(item).strip()],
            urgency_level=parsed.get("urgency_level"),
            max_downtime_minutes=_safe_int(parsed.get("max_downtime_minutes")),
            safety_critical=_safe_bool(parsed.get("safety_critical")),
        )

    def generate_rationale(
        self,
        fault_text: str,
        procedure_title: str,
        evidence_snippets: list[str],
    ) -> str | None:
        evidence_block = "\n".join(f"- {snippet}" for snippet in evidence_snippets[:3])
        prompt = (
            "Write a brief grounded rationale in 2 sentences maximum. "
            "Do not invent steps or evidence. Base the rationale only on the provided fault report, "
            "selected procedure title, and evidence snippets.\n\n"
            f"Fault report: {fault_text}\n"
            f"Selected procedure: {procedure_title}\n"
            f"Evidence:\n{evidence_block}"
        )
        return self._generate(prompt)

    def _generate(self, prompt: str) -> str | None:
        try:
            response = self.http_client.post(
                f"{self.settings.ollama_base_url}/api/generate",
                json={
                    "model": self.settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                },
            )
            response.raise_for_status()
            data = response.json()
            return str(data.get("response", "")).strip() or None
        except Exception:
            return None


def _safe_int(value: object) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _safe_bool(value: object) -> bool | None:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "yes"}:
            return True
        if lowered in {"false", "no"}:
            return False
    return None

