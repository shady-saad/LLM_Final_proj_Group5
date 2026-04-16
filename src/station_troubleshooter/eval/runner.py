from __future__ import annotations

from pydantic import BaseModel

from station_troubleshooter.config import Settings
from station_troubleshooter.eval.dataset import built_in_cases
from station_troubleshooter.retrieval.index_store import IndexStore
from station_troubleshooter.service import TroubleshootingService


class EvaluationSummary(BaseModel):
    total_cases: int
    procedure_hits: int
    escalation_matches: int
    case_results: list[dict[str, object]]


def run_evaluation(index: IndexStore, settings: Settings) -> EvaluationSummary:
    service = TroubleshootingService(index=index, settings=settings)
    procedure_hits = 0
    escalation_matches = 0
    case_results: list[dict[str, object]] = []
    for case in built_in_cases():
        response = service.run(case.fault_input.free_text, subsystem=case.fault_input.subsystem)
        if response.selected_procedure_id in case.expected_procedure_ids:
            procedure_hits += 1
        if response.escalation_status == case.expected_escalation_status:
            escalation_matches += 1
        case_results.append(
            {
                "case_id": case.case_id,
                "selected_procedure_id": response.selected_procedure_id,
                "escalation_status": response.escalation_status,
                "confidence": response.procedure_confidence,
            }
        )
    return EvaluationSummary(
        total_cases=len(built_in_cases()),
        procedure_hits=procedure_hits,
        escalation_matches=escalation_matches,
        case_results=case_results,
    )

