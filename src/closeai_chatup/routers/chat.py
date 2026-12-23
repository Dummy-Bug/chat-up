from typing import Annotated

from fastapi import APIRouter, Path

from closeai_chatup.deps import AppRuntimeDep, PoolDep, UserIdDep
from closeai_chatup.schemas import ChatRequest, ChatResponse, MessageResponse
from closeai_chatup.services import chat as chat_service
from closeai_chatup.services import threads as threads_service

router: APIRouter = APIRouter(prefix="/api/threads")


@router.get("/{thread_id}/messages", response_model=MessageResponse)
def list_thread_messages(
    thread_id: Annotated[str, Path()],
    user_id: UserIdDep,
) -> MessageResponse:
    return MessageResponse(thread_id=thread_id, messages=[])


@router.post("/{thread_id}/chat", response_model=ChatResponse)
def chat_in_thread(
    thread_id: Annotated[str, Path()],
    request: ChatRequest,
    pool: PoolDep,
    runtime: AppRuntimeDep,
    user_id: UserIdDep,
) -> ChatResponse:
    result = chat_service.chat_once(pool, runtime, user_id, thread_id, request.message)
    threads_service.touch_thread(pool, thread_id, user_id)
    return ChatResponse(reply=result["text"], thread_id=result["thread_id"])
