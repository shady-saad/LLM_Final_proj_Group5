from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

from station_troubleshooter.build_index import build_index_from_directory
from station_troubleshooter.config import get_settings
from station_troubleshooter.contracts.models import ChatCompletionRequest
from station_troubleshooter.api.openai_compat import available_models, handle_chat_completion
from station_troubleshooter.service import TroubleshootingService


settings = get_settings()
index = build_index_from_directory(settings.data_dir)
service = TroubleshootingService(index=index, settings=settings)
app = FastAPI(title="Station Troubleshooter API")


def _root_payload() -> dict[str, object]:
    return {
        "service": settings.project_name,
        "status": "ok",
        "docs": {
            "api_root": "/v1",
            "health": "/health",
            "models": "/v1/models",
            "chat_completions": "/v1/chat/completions",
        },
    }


@app.get("/")
def root() -> dict[str, object]:
    return _root_payload()


@app.head("/")
def root_head() -> JSONResponse:
    return JSONResponse(content=_root_payload())


@app.get("/favicon.ico")
def favicon() -> JSONResponse:
    return JSONResponse(content={"status": "ok"})


@app.get("/v1")
def api_root() -> dict[str, object]:
    return _root_payload()


@app.head("/v1")
def api_root_head() -> JSONResponse:
    return JSONResponse(content=_root_payload())


@app.get("/health")
def health() -> dict[str, object]:
    llm_status = service.llm_client.status()
    return {
        "status": "ok",
        "provider": llm_status.provider,
        "configured_model": llm_status.configured_model,
        "llm_available": llm_status.available,
        "detail": llm_status.detail,
    }


@app.get("/v1/models")
def get_models() -> JSONResponse:
    return JSONResponse(available_models(settings))


@app.post("/v1/chat/completions")
def chat_completions(request: ChatCompletionRequest) -> JSONResponse:
    response = handle_chat_completion(request, service=service, settings=settings)
    return JSONResponse(response.model_dump())


def run() -> None:
    uvicorn.run("station_troubleshooter.api.server:app", host=settings.host, port=settings.port, reload=False)
