from __future__ import annotations

from pathlib import Path


SUPPORTED_SUFFIXES = {".txt", ".md"}


def discover_documents(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(
        path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
    )

