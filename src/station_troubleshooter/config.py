from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class Settings(BaseModel):
    project_name: str = "station-troubleshooter"
    default_model: str = "station-troubleshooter-v1"
    artifact_dir: Path = Field(default_factory=lambda: Path(".artifacts"))
    data_dir: Path = Field(default_factory=lambda: Path("data/demo"))
    host: str = "0.0.0.0"
    port: int = 8000
    low_confidence_threshold: float = 0.45
    caution_confidence_threshold: float = 0.6
    default_max_downtime_minutes: int = 30
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:e4b"
    ollama_timeout_seconds: float = 20.0
    use_llm_for_fault_normalization: bool = True
    use_llm_for_rationale: bool = True

    @property
    def normalized_path(self) -> Path:
        return self.artifact_dir / "normalized_corpus.json"

    @property
    def index_path(self) -> Path:
        return self.artifact_dir / "index_snapshot.json"


def get_settings() -> Settings:
    settings = Settings()
    settings.artifact_dir.mkdir(parents=True, exist_ok=True)
    return settings
