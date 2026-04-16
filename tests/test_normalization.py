from pathlib import Path

from station_troubleshooter.build_index import ingest_documents
from station_troubleshooter.normalization.documents import build_page_records, extract_procedures


def test_extracts_procedure_steps_from_manual() -> None:
    documents = ingest_documents(Path("data/demo/manuals"))
    cooling_doc = next(document for document in documents if document.metadata.doc_id == "cooling-system-manual")
    pages = build_page_records(cooling_doc)
    procedures = extract_procedures(cooling_doc, pages)
    procedure = next(item for item in procedures if item.procedure_id == "2-4")
    assert procedure.title == "Responding to Cooling Pressure Drop After Restart"
    assert len(procedure.steps) == 3
    assert procedure.estimated_total_minutes == 18
    assert "cooling_loop" in procedure.applicable_subsystems

