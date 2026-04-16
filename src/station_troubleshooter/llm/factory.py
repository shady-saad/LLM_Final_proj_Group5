from __future__ import annotations

from station_troubleshooter.config import Settings
from station_troubleshooter.llm.base import LLMClient
from station_troubleshooter.llm.fallback import FallbackLLMClient
from station_troubleshooter.llm.ollama import OllamaClient


def build_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "ollama":
        return OllamaClient(settings)
    return FallbackLLMClient()
