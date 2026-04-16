from pathlib import Path

from station_troubleshooter.build_index import build_index_from_directory, ingest_documents
from station_troubleshooter.ingestion.discovery import discover_documents


def test_discover_documents() -> None:
    root = Path("data/demo")
    documents = discover_documents(root)
    assert len(documents) >= 4
    assert any(path.name == "cooling_system_manual.txt" for path in documents)


def test_ingest_documents_reads_demo_corpus() -> None:
    documents = ingest_documents(Path("data/demo"))
    ids = {document.metadata.doc_id for document in documents}
    assert "cooling-system-manual" in ids
    assert "distribution-operations-manual" in ids


def test_build_index_contains_chunks_and_procedures() -> None:
    index = build_index_from_directory(Path("data/demo"))
    assert len(index.snapshot.documents) >= 4
    assert len(index.snapshot.chunks) >= 4
    assert "2-4" in index.procedures
    assert "3-1" in index.procedures

