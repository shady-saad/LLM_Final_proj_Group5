from fastapi.testclient import TestClient

from station_troubleshooter.api.server import app


client = TestClient(app)


def test_root_endpoint_returns_service_metadata() -> None:
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "station-troubleshooter"
    assert payload["docs"]["health"] == "/health"


def test_root_head_returns_success() -> None:
    response = client.head("/")
    assert response.status_code == 200


def test_favicon_route_returns_success() -> None:
    response = client.get("/favicon.ico")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_root_endpoint_returns_success() -> None:
    response = client.get("/v1")
    assert response.status_code == 200
    payload = response.json()
    assert payload["docs"]["models"] == "/v1/models"


def test_api_root_head_returns_success() -> None:
    response = client.head("/v1")
    assert response.status_code == 200


def test_models_endpoint_returns_default_model() -> None:
    response = client.get("/v1/models")
    assert response.status_code == 200
    payload = response.json()
    assert payload["data"][0]["id"] == "station-troubleshooter-v1"


def test_health_endpoint_reports_llm_status() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "provider" in payload
    assert "llm_available" in payload


def test_chat_completions_endpoint_returns_grounded_text() -> None:
    response = client.post(
        "/v1/chat/completions",
        json={
            "model": "station-troubleshooter-v1",
            "messages": [
                {"role": "user", "content": "Cooling alarm triggered and pressure is dropping near pump bank A. High urgency. 20 minutes."}
            ],
        },
    )
    assert response.status_code == 200
    payload = response.json()
    content = payload["choices"][0]["message"]["content"]
    assert "Likely issue:" in content
    assert "Citations:" in content
    assert payload["metadata"]["structured_payload"]["selected_procedure_id"] == "2-4"
