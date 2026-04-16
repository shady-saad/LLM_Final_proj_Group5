from __future__ import annotations

from pathlib import Path
from typing import Protocol

from station_troubleshooter.contracts.models import ParsedDocument


class DocumentParser(Protocol):
    def supports(self, path: Path) -> bool: ...

    def parse_file(self, path: Path) -> ParsedDocument: ...

    def parser_name(self) -> str: ...

