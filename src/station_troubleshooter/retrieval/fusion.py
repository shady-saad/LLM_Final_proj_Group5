from __future__ import annotations


def fuse_scores(lexical: float, semantic: float, metadata_bonus: float = 0.0) -> float:
    return (lexical * 0.45) + (semantic * 0.45) + metadata_bonus

