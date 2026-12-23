from typing import Annotated

from fastapi import APIRouter, Path

from closeai_chatup.deps import AppRuntimeDep, PoolDep, UserIdDep
from closeai_chatup.schemas import (
    ChatRequest,
    ChatResponse,
    MessageItem,
    MessageResponse,
)
from closeai_chatup.services import chat as chat_service
from closeai_chatup.services import threads as threads_service

router: APIRouter = APIRouter(prefix="/api/threads")


def to_message_item(item: dict[str, str]) -> MessageItem:
    return MessageItem(role=item["role"], content=item["content"])


def to_chat_response(reply: str, thread_id: str) -> ChatResponse:
    return ChatResponse(reply=reply, thread_id=thread_id)


@router.get("/{thread_id}/messages", response_model=MessageResponse)
def list_thread_messages(
    thread_id: Annotated[str, Path()],
    pool: PoolDep,
    runtime: AppRuntimeDep,
    user_id: UserIdDep,
) -> MessageResponse:
    history = chat_service.get_chat_history(pool, runtime, user_id, thread_id)
    messages: list[MessageItem] = []
    for item in history:
        messages.append(to_message_item(item))
    return MessageResponse(thread_id=thread_id, messages=messages)


@router.post("/{thread_id}/chat", response_model=ChatResponse)
def chat_in_thread(
    thread_id: Annotated[str, Path()],
    request: ChatRequest,
    pool: PoolDep,
    runtime: AppRuntimeDep,
    user_id: UserIdDep,
) -> ChatResponse:
    reply = chat_service.chat_once(pool, runtime, user_id, thread_id, request.message)
    threads_service.touch_thread(pool, thread_id, user_id)
    return to_chat_response(reply, thread_id)
