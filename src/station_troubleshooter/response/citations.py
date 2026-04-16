from __future__ import annotations

from station_troubleshooter.contracts.models import RetrievalResult


def collect_citations(results: list[RetrievalResult]) -> list[str]:
    seen: set[str] = set()
    citations: list[str] = []
    for result in results:
        if result.citation not in seen:
            seen.add(result.citation)
            citations.append(result.citation)
    return citations

