from __future__ import annotations

from collections import Counter

from station_troubleshooter.contracts.models import ChunkRecord


def lexical_score(query_tokens: list[str], chunk: ChunkRecord) -> float:
    if not query_tokens or not chunk.tokens:
        return 0.0
    query_counts = Counter(query_tokens)
    chunk_counts = Counter(chunk.tokens)
    overlap = sum(min(count, chunk_counts[token]) for token, count in query_counts.items())
    return overlap / max(1, len(chunk.tokens))

