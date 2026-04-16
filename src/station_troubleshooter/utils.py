from __future__ import annotations

import re
from pathlib import Path


TOKEN_RE = re.compile(r"[a-zA-Z0-9_\-]+")
PAGE_SPLIT_RE = re.compile(r"^\s*---\s*PAGE\s*---\s*$", re.IGNORECASE | re.MULTILINE)


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "item"


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def normalize_whitespace(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text).strip()


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")

