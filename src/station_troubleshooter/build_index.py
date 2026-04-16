from __future__ import annotations

from pathlib import Path

from station_troubleshooter.contracts.models import ParsedDocument
from station_troubleshooter.ingestion.discovery import discover_documents
from station_troubleshooter.ingestion.parsers.text_parser import TextParser
from station_troubleshooter.normalization.documents import build_chunks, build_page_records, extract_procedures
from station_troubleshooter.retrieval.index_store import IndexSnapshot, IndexStore


def ingest_documents(root: Path) -> list[ParsedDocument]:
    parser = TextParser()
    documents: list[ParsedDocument] = []
    for path in discover_documents(root):
        if parser.supports(path):
            documents.append(parser.parse_file(path))
    return documents


def build_index_from_directory(root: Path) -> IndexStore:
    parsed_documents = ingest_documents(root)
    all_pages = []
    all_procedures = []
    for document in parsed_documents:
        pages = build_page_records(document)
        procedures = extract_procedures(document, pages)
        all_pages.extend(pages)
        all_procedures.extend(procedures)
    doc_types = {document.metadata.doc_id: document.metadata.doc_type for document in parsed_documents}
    chunks = build_chunks(all_pages, all_procedures, doc_types)
    snapshot = IndexSnapshot(
        documents=[document.metadata for document in parsed_documents],
        pages=all_pages,
        chunks=chunks,
        procedures=all_procedures,
    )
    return IndexStore(snapshot)

