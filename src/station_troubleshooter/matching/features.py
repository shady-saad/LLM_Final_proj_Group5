from __future__ import annotations

from station_troubleshooter.contracts.models import CandidateProcedure, FaultInput, RetrievalResult
from station_troubleshooter.utils import tokenize


def procedure_feature_score(
    fault: FaultInput,
    procedure: CandidateProcedure,
    retrieval_results: list[RetrievalResult],
) -> tuple[float, dict[str, float]]:
    query_tokens = set(tokenize(fault.free_text))
    trigger_overlap = len(query_tokens & set(procedure.trigger_terms)) / max(1, len(set(procedure.trigger_terms)))
    subsystem_match = 0.15 if fault.subsystem and fault.subsystem in procedure.applicable_subsystems else 0.0
    evidence_scores = [result.fused_score for result in retrieval_results if result.metadata.get("procedure_id") == procedure.procedure_id]
    evidence_support = max(evidence_scores) if evidence_scores else 0.0
    coverage = min(1.0, len(evidence_scores) / max(1, len(procedure.steps)))
    score = (trigger_overlap * 0.4) + (evidence_support * 0.4) + (coverage * 0.2) + subsystem_match
    return score, {
        "trigger_overlap": trigger_overlap,
        "evidence_support": evidence_support,
        "coverage": coverage,
        "subsystem_match": subsystem_match,
    }

