from __future__ import annotations

from station_troubleshooter.llm.base import FaultNormalizationHint, LLMClient, LLMStatus


class FallbackLLMClient:
    def provider_name(self) -> str:
        return "fallback"

    def status(self) -> LLMStatus:
        return LLMStatus(
            provider=self.provider_name(),
            configured_model="deterministic",
            available=True,
            detail="Using deterministic fallback behavior.",
        )

    def normalize_fault_text(self, text: str) -> FaultNormalizationHint | None:
        return None

    def generate_rationale(
        self,
        fault_text: str,
        procedure_title: str,
        evidence_snippets: list[str],
    ) -> str | None:
        return None

