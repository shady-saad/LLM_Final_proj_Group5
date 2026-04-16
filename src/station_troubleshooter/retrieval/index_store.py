from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from station_troubleshooter.contracts.models import CandidateProcedure, ChunkRecord, DocumentMetadata, PageRecord


class IndexSnapshot(BaseModel):
    documents: list[DocumentMetadata]
    pages: list[PageRecord]
    chunks: list[ChunkRecord]
    procedures: list[CandidateProcedure]


class IndexStore:
    def __init__(self, snapshot: IndexSnapshot) -> None:
        self.snapshot = snapshot
        self.documents = {doc.doc_id: doc for doc in snapshot.documents}
        self.pages = {page.page_id: page for page in snapshot.pages}
        self.chunks = snapshot.chunks
        self.procedures = {procedure.procedure_id: procedure for procedure in snapshot.procedures}

    def save(self, path: Path) -> None:
        path.write_text(self.snapshot.model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "IndexStore":
        return cls(IndexSnapshot.model_validate_json(path.read_text(encoding="utf-8")))

