from __future__ import annotations

import re
from collections.abc import Iterable

from station_troubleshooter.contracts.models import CandidateProcedure, ChunkRecord, PageRecord, ParsedDocument, SchematicReference, StepRecord
from station_troubleshooter.utils import normalize_whitespace, slugify, tokenize


HEADING_RE = re.compile(r"^(chapter\s+\d+|section\s+\d+|procedure\s+[\w\.\-]+|system\s*:\s*.+)$", re.IGNORECASE)
PROCEDURE_RE = re.compile(r"^procedure\s+([\w\.\-]+)\s*:\s*(.+)$", re.IGNORECASE)
ESTIMATE_RE = re.compile(r"estimated\s+time\s*:\s*(\d+)\s*minutes?", re.IGNORECASE)
SCHEMATIC_REF_RE = re.compile(r"\b(?:[A-Z]{1,5}-\d{1,4}|[A-Z]{2,}_[A-Z0-9_]+|PUMP_BANK_[A-Z])\b")


def build_page_records(document: ParsedDocument) -> list[PageRecord]:
    pages: list[PageRecord] = []
    for page in document.pages:
        normalized_text = normalize_whitespace(page.normalized_text)
        section_path = [
            line.strip()
            for line in page.raw_text.splitlines()
            if HEADING_RE.match(line.strip()) and len(line.strip()) < 120
        ]
        procedure_markers = [match.group(0) for match in PROCEDURE_RE.finditer(page.raw_text)]
        schematic_refs = [SchematicReference(value=ref) for ref in sorted(set(SCHEMATIC_REF_RE.findall(page.raw_text)))]
        pages.append(
            PageRecord(
                page_id=f"{document.metadata.doc_id}:p{page.page_number:04d}",
                doc_id=document.metadata.doc_id,
                page_number=page.page_number,
                section_path=section_path,
                raw_text=page.raw_text,
                normalized_text=normalized_text,
                procedure_markers=procedure_markers,
                schematic_refs=schematic_refs,
            )
        )
    return pages


def extract_procedures(document: ParsedDocument, page_records: list[PageRecord]) -> list[CandidateProcedure]:
    procedures: list[CandidateProcedure] = []
    for page in page_records:
        current_id: str | None = None
        current_title: str | None = None
        current_lines: list[str] = []
        estimated = 15
        for raw_line in page.raw_text.splitlines() + ["Procedure END: sentinel"]:
            line = raw_line.strip()
            match = PROCEDURE_RE.match(line)
            if match:
                if current_id and current_title:
                    procedures.append(
                        _procedure_from_block(
                            procedure_id=current_id,
                            title=current_title,
                            page=page,
                            lines=current_lines,
                            estimated_total=estimated,
                        )
                    )
                current_id = slugify(match.group(1))
                current_title = match.group(2).strip()
                current_lines = []
                estimated = 15
                continue
            estimate_match = ESTIMATE_RE.search(line)
            if estimate_match:
                estimated = int(estimate_match.group(1))
            if current_id:
                current_lines.append(line)
        # sentinel flush happens in loop
    return procedures


def _procedure_from_block(
    procedure_id: str,
    title: str,
    page: PageRecord,
    lines: Iterable[str],
    estimated_total: int,
) -> CandidateProcedure:
    clean_lines = [line for line in lines if line]
    step_lines = [
        line
        for line in clean_lines
        if re.match(r"^(?:\d+[\.\)]|-)\s+", line)
    ]
    if not step_lines:
        step_lines = clean_lines[:3]
    step_minutes = max(1, estimated_total // max(1, len(step_lines)))
    steps: list[StepRecord] = []
    for index, line in enumerate(step_lines, start=1):
        instruction = re.sub(r"^(?:\d+[\.\)]|-)\s+", "", line).strip()
        tags = []
        lower = instruction.lower()
        if "verify" in lower or "check" in lower:
            tags.append("triage")
        if "escalate" in lower or "stop" in lower:
            tags.append("escalate")
        steps.append(
            StepRecord(
                step_id=f"{procedure_id}-step-{index}",
                procedure_id=procedure_id,
                order=index,
                instruction=instruction,
                estimated_minutes=step_minutes,
                citation_ids=[page.page_id],
                tags=tags,
                stop_conditions=["Escalate if the expected observation is not met."],
            )
        )
    body_text = " ".join(clean_lines)
    trigger_terms = sorted(set(tokenize(title) + tokenize(body_text)))[:20]
    applicable_subsystems: list[str] = []
    doc_and_title = f"{page.doc_id} {title}".lower()
    if "cooling" in doc_and_title:
        applicable_subsystems.append("cooling_loop")
    if "distribution" in doc_and_title or "breaker" in doc_and_title:
        applicable_subsystems.append("distribution")
    return CandidateProcedure(
        procedure_id=procedure_id,
        doc_id=page.doc_id,
        title=title,
        section_path=page.section_path,
        trigger_terms=trigger_terms,
        applicable_subsystems=applicable_subsystems,
        estimated_total_minutes=estimated_total,
        step_ids=[step.step_id for step in steps],
        source_page_ids=[page.page_id],
        steps=steps,
    )


def build_chunks(page_records: list[PageRecord], procedures: list[CandidateProcedure], doc_types: dict[str, str]) -> list[ChunkRecord]:
    procedure_by_page = {
        page_id: procedure.procedure_id
        for procedure in procedures
        for page_id in procedure.source_page_ids
    }
    chunks: list[ChunkRecord] = []
    for page in page_records:
        paragraphs = [normalize_whitespace(block) for block in page.raw_text.split("\n\n") if block.strip()]
        if not paragraphs:
            paragraphs = [page.normalized_text]
        for index, paragraph in enumerate(paragraphs, start=1):
            chunk_id = f"{page.page_id}:c{index:02d}"
            chunks.append(
                ChunkRecord(
                    chunk_id=chunk_id,
                    doc_id=page.doc_id,
                    page_id=page.page_id,
                    doc_type=doc_types.get(page.doc_id, "other"),  # type: ignore[arg-type]
                    section_path=page.section_path,
                    text=paragraph,
                    tokens=tokenize(paragraph),
                    procedure_id=procedure_by_page.get(page.page_id),
                    metadata={"schematic_refs": [ref.value for ref in page.schematic_refs]},
                )
            )
    return chunks
