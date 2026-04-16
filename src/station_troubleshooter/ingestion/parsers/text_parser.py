from __future__ import annotations

from pathlib import Path

from station_troubleshooter.contracts.models import DocumentMetadata, ParsedDocument, ParsedPage
from station_troubleshooter.utils import PAGE_SPLIT_RE, load_text, slugify


class TextParser:
    def supports(self, path: Path) -> bool:
        return path.suffix.lower() in {".txt", ".md"}

    def parser_name(self) -> str:
        return "text-parser"

    def parse_file(self, path: Path) -> ParsedDocument:
        content = load_text(path)
        pages = [segment.strip() for segment in PAGE_SPLIT_RE.split(content) if segment.strip()]
        if not pages:
            pages = [content]
        doc_type = "schematic" if "schematic" in path.parts or "schematic" in path.stem.lower() else "manual"
        metadata = DocumentMetadata(
            doc_id=slugify(path.stem),
            source_path=str(path),
            doc_type=doc_type,  # type: ignore[arg-type]
            title=path.stem.replace("_", " ").title(),
            source_format=path.suffix.lower().lstrip("."),
            parser_name=self.parser_name(),
            page_count=len(pages),
        )
        return ParsedDocument(
            metadata=metadata,
            pages=[
                ParsedPage(page_number=index + 1, raw_text=page, normalized_text=page)
                for index, page in enumerate(pages)
            ],
        )

