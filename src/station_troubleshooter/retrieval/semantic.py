from __future__ import annotations

from difflib import SequenceMatcher

from station_troubleshooter.contracts.models import ChunkRecord


def semantic_score(query_text: str, query_tokens: list[str], chunk: ChunkRecord) -> float:
    token_overlap = len(set(query_tokens) & set(chunk.tokens)) / max(1, len(set(query_tokens) | set(chunk.tokens)))
    fuzzy = SequenceMatcher(None, query_text.lower(), chunk.text.lower()).ratio()
    return (token_overlap * 0.7) + (fuzzy * 0.3)

