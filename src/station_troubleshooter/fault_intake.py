from __future__ import annotations

import re
from datetime import datetime, timezone

from station_troubleshooter.config import Settings
from station_troubleshooter.contracts.models import ChatCompletionRequest, FaultInput
from station_troubleshooter.llm.base import FaultNormalizationHint, LLMClient


URGENCY_KEYWORDS = {
    "critical": "critical",
    "urgent": "high",
    "high": "high",
    "medium": "medium",
    "low": "low",
}


def parse_fault_input(
    text: str,
    settings: Settings,
    subsystem: str | None = None,
    llm_client: LLMClient | None = None,
) -> FaultInput:
    lowered = text.lower()
    urgency = "medium"
    for keyword, level in URGENCY_KEYWORDS.items():
        if keyword in lowered:
            urgency = level
            break
    downtime_match = re.search(r"(\d+)\s*(?:minute|min|mins)", lowered)
    max_downtime = int(downtime_match.group(1)) if downtime_match else settings.default_max_downtime_minutes
    safety_critical = any(term in lowered for term in ["fire", "overheat", "critical", "shutdown", "smoke"])
    symptoms = [phrase.strip() for phrase in re.split(r"[,\.;]", text) if phrase.strip()]
    normalized_text = text.strip()

    hint: FaultNormalizationHint | None = None
    if settings.use_llm_for_fault_normalization and llm_client is not None:
        hint = llm_client.normalize_fault_text(text)
    if hint:
        normalized_text = hint.normalized_text or normalized_text
        if hint.observed_symptoms:
            symptoms = hint.observed_symptoms[:6]
        if hint.urgency_level in {"low", "medium", "high", "critical"}:
            urgency = hint.urgency_level
        if hint.max_downtime_minutes is not None:
            max_downtime = hint.max_downtime_minutes
        if hint.safety_critical is not None:
            safety_critical = hint.safety_critical

    return FaultInput(
        report_id=f"report-{int(datetime.now(tz=timezone.utc).timestamp())}",
        timestamp=datetime.now(tz=timezone.utc),
        subsystem=subsystem,
        free_text=normalized_text,
        observed_symptoms=symptoms[:6],
        urgency_level=urgency,  # type: ignore[arg-type]
        max_downtime_minutes=max_downtime,
        safety_critical=safety_critical,
    )


def from_chat_request(
    request: ChatCompletionRequest,
    settings: Settings,
    llm_client: LLMClient | None = None,
) -> FaultInput:
    user_messages = [message.content for message in request.messages if message.role == "user"]
    free_text = user_messages[-1] if user_messages else ""
    return parse_fault_input(free_text, settings=settings, llm_client=llm_client)
