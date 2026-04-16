from __future__ import annotations

from station_troubleshooter.config import Settings
from station_troubleshooter.contracts.models import FaultInput


def determine_escalation(
    fault: FaultInput,
    confidence: float,
    citations: list[str],
    exceeds_budget: bool,
    settings: Settings,
) -> tuple[str, str | None]:
    if not citations:
        return "insufficient_evidence", "No supporting citations were available."
    if fault.safety_critical and confidence < 0.8:
        return "supervisor_review", "Safety-critical condition with limited confidence."
    if confidence < settings.low_confidence_threshold:
        return "insufficient_evidence", "Evidence is too weak to recommend a reliable procedure."
    if exceeds_budget and confidence < settings.caution_confidence_threshold:
        return "manual_consult_required", "Available procedures exceed the requested downtime budget."
    if exceeds_budget:
        return "caution", "Procedure likely exceeds the requested downtime budget."
    if confidence < settings.caution_confidence_threshold:
        return "caution", "Recommendation is grounded but confidence is limited."
    return "none", None

