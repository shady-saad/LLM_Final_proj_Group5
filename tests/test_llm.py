import httpx

from station_troubleshooter.config import Settings
from station_troubleshooter.llm.ollama import OllamaClient


class StubResponse:
    def __init__(self, payload: dict[str, object], status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code

    def json(self) -> dict[str, object]:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("boom", request=None, response=None)


class StubHTTPClient:
    def __init__(self, *, tags_payload: dict[str, object] | None = None, generate_payload: dict[str, object] | None = None, fail: bool = False) -> None:
        self.tags_payload = tags_payload or {"models": [{"name": "gemma4:e4b"}]}
        self.generate_payload = generate_payload or {"response": "{\"normalized_text\": \"Normalized\", \"observed_symptoms\": [\"alarm\"], \"urgency_level\": \"high\"}"}
        self.fail = fail

    def get(self, url: str) -> StubResponse:
        if self.fail:
            raise httpx.ConnectError("down")
        return StubResponse(self.tags_payload)

    def post(self, url: str, json: dict[str, object]) -> StubResponse:
        if self.fail:
            raise httpx.ConnectError("down")
        return StubResponse(self.generate_payload)


def test_ollama_status_detects_available_model() -> None:
    client = OllamaClient(Settings(), http_client=StubHTTPClient())
    status = client.status()
    assert status.available is True
    assert status.configured_model == "gemma4:e4b"


def test_ollama_normalization_parses_json_response() -> None:
    client = OllamaClient(Settings(), http_client=StubHTTPClient())
    hint = client.normalize_fault_text("Cooling alarm. High urgency.")
    assert hint is not None
    assert hint.normalized_text == "Normalized"
    assert hint.observed_symptoms == ["alarm"]
    assert hint.urgency_level == "high"


def test_ollama_client_gracefully_handles_failure() -> None:
    client = OllamaClient(Settings(), http_client=StubHTTPClient(fail=True))
    assert client.normalize_fault_text("anything") is None
    assert client.generate_rationale("fault", "procedure", ["evidence"]) is None
    assert client.status().available is False
