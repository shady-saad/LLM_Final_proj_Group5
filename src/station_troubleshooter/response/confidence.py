from __future__ import annotations


def compute_confidence(
    top_procedure_score: float,
    second_procedure_score: float,
    retrieval_support: float,
    citation_count: int,
) -> float:
    margin = max(0.0, top_procedure_score - second_procedure_score)
    citation_factor = min(1.0, citation_count / 3)
    confidence = (top_procedure_score * 0.55) + (margin * 0.2) + (retrieval_support * 0.15) + (citation_factor * 0.1)
    return round(min(1.0, confidence), 3)

