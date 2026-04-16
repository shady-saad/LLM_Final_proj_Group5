from __future__ import annotations

from station_troubleshooter.contracts.models import EvaluationCase, FaultInput


def built_in_cases() -> list[EvaluationCase]:
    return [
        EvaluationCase(
            case_id="cooling-pressure-drop",
            fault_input=FaultInput(
                report_id="eval-1",
                free_text="Cooling alarm triggered and pressure is dropping near pump bank A. High urgency. 20 minutes.",
                subsystem="cooling_loop",
                urgency_level="high",
                max_downtime_minutes=20,
                safety_critical=True,
            ),
            expected_relevant_doc_ids=["cooling-system-manual"],
            expected_procedure_ids=["2-4"],
            expected_escalation_status="caution",
            expected_time_bucket="fits_budget",
        ),
        EvaluationCase(
            case_id="feeder-breaker-trip",
            fault_input=FaultInput(
                report_id="eval-2",
                free_text="Feeder breaker trip on panel CB-12 after restart. Downtime limit 10 minutes.",
                subsystem="distribution",
                urgency_level="medium",
                max_downtime_minutes=10,
            ),
            expected_relevant_doc_ids=["distribution-operations-manual"],
            expected_procedure_ids=["3-1"],
            expected_escalation_status="caution",
            expected_time_bucket="exceeds_budget",
        ),
    ]

