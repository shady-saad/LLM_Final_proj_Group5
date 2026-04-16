from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class FaultNormalizationHint:
    normalized_text: str
    observed_symptoms: list[str]
    urgency_level: str | None = None
    max_downtime_minutes: int | None = None
    safety_critical: bool | None = None


@dataclass
class LLMStatus:
    provider: str
    configured_model: str
    available: bool
    detail: str


class LLMClient(Protocol):
    def provider_name(self) -> str: ...

    def status(self) -> LLMStatus: ...

    def normalize_fault_text(self, text: str) -> FaultNormalizationHint | None: ...

    def generate_rationale(
        self,
        fault_text: str,
        procedure_title: str,
        evidence_snippets: list[str],
    ) -> str | None: ...

