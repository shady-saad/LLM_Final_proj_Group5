from __future__ import annotations

from station_troubleshooter.contracts.models import RetrievalResult
from station_troubleshooter.retrieval.fusion import fuse_scores
from station_troubleshooter.retrieval.index_store import IndexStore
from station_troubleshooter.retrieval.lexical import lexical_score
from station_troubleshooter.retrieval.semantic import semantic_score
from station_troubleshooter.utils import tokenize


def search(index: IndexStore, query_id: str, query_text: str, subsystem: str | None = None, top_k: int = 5) -> list[RetrievalResult]:
    query_tokens = tokenize(query_text)
    results: list[RetrievalResult] = []
    for chunk in index.chunks:
        lexical = lexical_score(query_tokens, chunk)
        semantic = semantic_score(query_text, query_tokens, chunk)
        metadata_bonus = 0.0
        if subsystem and subsystem in " ".join(chunk.section_path).lower():
            metadata_bonus += 0.08
        if subsystem and subsystem in chunk.text.lower():
            metadata_bonus += 0.05
        fused = fuse_scores(lexical, semantic, metadata_bonus)
        if fused <= 0:
            continue
        page = index.pages[chunk.page_id]
        citation = f"{index.documents[chunk.doc_id].title}, p.{page.page_number}"
        if page.section_path:
            citation = f"{citation}, {' > '.join(page.section_path)}"
        results.append(
            RetrievalResult(
                query_id=query_id,
                result_id=chunk.chunk_id,
                doc_id=chunk.doc_id,
                page_id=chunk.page_id,
                chunk_id=chunk.chunk_id,
                doc_type=chunk.doc_type,
                text_snippet=chunk.text[:240],
                lexical_score=lexical,
                semantic_score=semantic,
                fused_score=fused,
                rank=0,
                citation=citation,
                metadata=chunk.metadata | {"procedure_id": chunk.procedure_id},
            )
        )
    ranked = sorted(results, key=lambda item: item.fused_score, reverse=True)[:top_k]
    for idx, result in enumerate(ranked, start=1):
        result.rank = idx
    return ranked

