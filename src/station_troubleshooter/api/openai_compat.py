from __future__ import annotations

from time import time

from station_troubleshooter.config import Settings
from station_troubleshooter.contracts.models import ChatCompletionChoice, ChatCompletionRequest, ChatCompletionResponse, ChatMessage
from station_troubleshooter.response.render import render_chat_markdown
from station_troubleshooter.service import TroubleshootingService


def available_models(settings: Settings) -> dict[str, object]:
    return {
        "object": "list",
        "data": [
            {
                "id": settings.default_model,
                "object": "model",
                "created": int(time()),
                "owned_by": settings.project_name,
            }
        ],
    }


def handle_chat_completion(
    request: ChatCompletionRequest,
    service: TroubleshootingService,
    settings: Settings,
) -> ChatCompletionResponse:
    user_messages = [message.content for message in request.messages if message.role == "user"]
    free_text = user_messages[-1] if user_messages else ""
    response = service.run(free_text)
    content = render_chat_markdown(response)
    return ChatCompletionResponse(
        id=f"chatcmpl-{int(time())}",
        created=int(time()),
        model=request.model,
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatMessage(role="assistant", content=content),
            )
        ],
        metadata={"structured_payload": response.model_dump()},
    )
