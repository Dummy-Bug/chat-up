from typing import Annotated

from fastapi import APIRouter, Path
from fastapi.responses import StreamingResponse

from closeai_chatup.deps import AppRuntimeDep, PoolDep, UserIdDep
from closeai_chatup.schemas import (
    ChatRequest,
    ChatResponse,
    CompactionSummaryResponse,
    CompactThreadResponse,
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


SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
    "Connection": "keep-alive",
}
SSE_MEDIA_TYPE = "text/event-stream"


@router.post("/{thread_id}/chat/stream")
def stream_chat_in_thread(
        thread_id: Annotated[str, Path()],
        body: ChatRequest,
        pool: PoolDep,
        runtime: AppRuntimeDep,
        user_id: UserIdDep,
) -> StreamingResponse:
    sse_event = chat_service.chat_stream(pool, runtime, user_id, thread_id, body.message)

    return StreamingResponse(
        content=sse_event,
        media_type=SSE_MEDIA_TYPE,
        headers=SSE_HEADERS,
    )


@router.get("/{thread_id}/compaction", response_model=CompactionSummaryResponse)
def get_thread_compaction_summary(
        thread_id: Annotated[str, Path()],
        pool: PoolDep,
        runtime: AppRuntimeDep,
        user_id: UserIdDep,
) -> CompactionSummaryResponse:
    return chat_service.get_thread_compaction(pool, runtime, user_id, thread_id)


@router.post("/{thread_id}/compact", response_model=CompactThreadResponse)
def compact_thread(
        thread_id: Annotated[str, Path()],
        pool: PoolDep,
        runtime: AppRuntimeDep,
        user_id: UserIdDep,
) -> CompactThreadResponse:
    return chat_service.compact_thread_history(pool, runtime, user_id, thread_id)
