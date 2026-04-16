from __future__ import annotations

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from station_troubleshooter.build_index import build_index_from_directory, ingest_documents
from station_troubleshooter.config import get_settings
from station_troubleshooter.eval.runner import run_evaluation
from station_troubleshooter.response.render import render_chat_markdown
from station_troubleshooter.service import TroubleshootingService


app = typer.Typer(help="Developer CLI for the station troubleshooting prototype.")
console = Console()


@app.command()
def ingest(root: Path | None = None) -> None:
    settings = get_settings()
    source_root = root or settings.data_dir
    documents = ingest_documents(source_root)
    table = Table(title="Ingested Documents")
    table.add_column("doc_id")
    table.add_column("type")
    table.add_column("pages")
    for document in documents:
        table.add_row(document.metadata.doc_id, document.metadata.doc_type, str(document.metadata.page_count))
    console.print(table)


@app.command()
def index(root: Path | None = None) -> None:
    settings = get_settings()
    source_root = root or settings.data_dir
    built = build_index_from_directory(source_root)
    built.save(settings.index_path)
    console.print(f"Saved index snapshot to {settings.index_path}")


@app.command()
def query(text: str, subsystem: str | None = None) -> None:
    settings = get_settings()
    built = build_index_from_directory(settings.data_dir)
    service = TroubleshootingService(index=built, settings=settings)
    response = service.run(text, subsystem=subsystem)
    console.print(render_chat_markdown(response))


@app.command()
def eval() -> None:
    settings = get_settings()
    built = build_index_from_directory(settings.data_dir)
    summary = run_evaluation(index=built, settings=settings)
    console.print_json(data=json.loads(summary.model_dump_json()))

