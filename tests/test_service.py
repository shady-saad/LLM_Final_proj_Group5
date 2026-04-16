from pathlib import Path

from station_troubleshooter.build_index import build_index_from_directory
from station_troubleshooter.config import get_settings
from station_troubleshooter.llm.base import FaultNormalizationHint, LLMStatus
from station_troubleshooter.service import TroubleshootingService


class StubLLMClient:
    def __init__(self, *, available: bool = True) -> None:
        self.available = available

    def provider_name(self) -> str:
        return "stub"

    def status(self) -> LLMStatus:
        return LLMStatus(
            provider="stub",
            configured_model="stub-model",
            available=self.available,
            detail="stub unavailable" if not self.available else "stub ok",
        )

    def normalize_fault_text(self, text: str) -> FaultNormalizationHint | None:
        lowered = text.lower()
        return FaultNormalizationHint(
            normalized_text=f"{text} normalized",
            observed_symptoms=["cooling alarm", "pressure drop"] if "cooling" in lowered else ["breaker trip", "restart fault"],
            urgency_level="high" if "high urgency" in lowered else "medium",
            max_downtime_minutes=20 if "20 minutes" in lowered else 5 if "5 minutes" in lowered else None,
            safety_critical="shutdown" in lowered or "smoke" in lowered,
        )

    def generate_rationale(self, fault_text: str, procedure_title: str, evidence_snippets: list[str]) -> str | None:
        return f"Rationale for {procedure_title}"


def test_service_returns_grounded_response() -> None:
    settings = get_settings()
    index = build_index_from_directory(Path("data/demo"))
    service = TroubleshootingService(index=index, settings=settings, llm_client=StubLLMClient())
    response = service.run(
        "Cooling alarm triggered and pressure is dropping near pump bank A. High urgency. 20 minutes.",
        subsystem="cooling_loop",
    )
    assert response.selected_procedure_id == "2-4"
    assert response.citations
    assert response.immediate_steps
    assert response.escalation_status in {"none", "caution", "supervisor_review"}
    assert any("Rationale for" in note for note in response.notes)


def test_time_budget_can_force_caution_path() -> None:
    settings = get_settings()
    index = build_index_from_directory(Path("data/demo"))
    service = TroubleshootingService(index=index, settings=settings, llm_client=StubLLMClient())
    response = service.run(
        "Feeder breaker trip on panel CB-12 after restart. 5 minutes available.",
        subsystem="distribution",
    )
    assert response.selected_procedure_id == "3-1"
    assert response.escalation_status in {"caution", "manual_consult_required"}


def test_service_falls_back_when_llm_is_unavailable() -> None:
    settings = get_settings()
    index = build_index_from_directory(Path("data/demo"))
    service = TroubleshootingService(index=index, settings=settings, llm_client=StubLLMClient(available=False))
    response = service.run(
        "Cooling alarm triggered and pressure is dropping near pump bank A. High urgency. 20 minutes.",
        subsystem="cooling_loop",
    )
    assert response.selected_procedure_id == "2-4"
    assert any("LLM fallback active" in note for note in response.notes)
