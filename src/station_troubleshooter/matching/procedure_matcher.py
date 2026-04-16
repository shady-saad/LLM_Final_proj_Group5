from __future__ import annotations

from station_troubleshooter.contracts.models import CandidateProcedure, FaultInput, IssueHypothesis, RetrievalResult
from station_troubleshooter.matching.features import procedure_feature_score
from station_troubleshooter.retrieval.index_store import IndexStore


def match_procedures(
    index: IndexStore,
    fault: FaultInput,
    retrieval_results: list[RetrievalResult],
    top_k: int = 3,
) -> tuple[list[IssueHypothesis], list[tuple[CandidateProcedure, float, dict[str, float]]]]:
    scored: list[tuple[CandidateProcedure, float, dict[str, float]]] = []
    for procedure in index.procedures.values():
        score, feature_map = procedure_feature_score(fault, procedure, retrieval_results)
        if score <= 0:
            continue
        scored.append((procedure, score, feature_map))
    ranked = sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]
    hypotheses = [
        IssueHypothesis(label=procedure.title, score=round(score, 3))
        for procedure, score, _ in ranked
    ]
    return hypotheses, ranked

