from typing import Iterator

from langchain_core.runnables import RunnableConfig
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.agents.runtime import AppRuntime
from closeai_chatup.agents.streaming import iter_chat_sse_events
from closeai_chatup.agents.utils import build_chat_config, get_thread_messages
from closeai_chatup.schemas import CompactionSummaryResponse, CompactThreadResponse
from closeai_chatup.services import threads as threads_service

SUMMARY_PREVIEW_LENGTH: int = 240
NOTHING_TO_COMPACT: str = "Nothing to compact yet."


def chat_once(
        pool: ConnectionPool[Connection[DictRow]],
        runtime: AppRuntime,
        user_id: str,
        thread_id: str,
        message: str,
) -> str:
    threads_service.ensure_thread_belongs_to_user(pool, thread_id, user_id)

    return runtime.chat(user_id, thread_id, message)


def chat_stream(
        pool: ConnectionPool[Connection[DictRow]],
        runtime: AppRuntime,
        user_id: str,
        thread_id: str,
        user_message: str,
) -> Iterator[str]:
    threads_service.ensure_thread_belongs_to_user(pool, thread_id, user_id)

    config: RunnableConfig = build_chat_config(user_id, thread_id)

    def stream_events() -> Iterator[str]:
        yield from iter_chat_sse_events(
            runtime.agent,
            user_message,
            config,
            thread_id,
        )
        messages = get_thread_messages(runtime.agent, config)
        runtime.memory_runtime.schedule_background(messages, config)
        threads_service.touch_thread(pool, thread_id, user_id)

    return stream_events()


def get_chat_history(
        pool: ConnectionPool[Connection[DictRow]],
        runtime: AppRuntime,
        user_id: str,
        thread_id: str,
) -> list[dict[str, str]]:
    threads_service.ensure_thread_belongs_to_user(pool, thread_id, user_id)

    return runtime.get_chat_history(user_id, thread_id)


def get_thread_compaction(
        pool: ConnectionPool[Connection[DictRow]],
        runtime: AppRuntime,
        user_id: str,
        thread_id: str,
) -> CompactionSummaryResponse:
    threads_service.ensure_thread_belongs_to_user(pool, thread_id, user_id)
    summary = runtime.get_compaction_summary(user_id, thread_id)
    return CompactionSummaryResponse(
        thread_id=thread_id,
        has_compaction=summary is not None,
        summary=summary,
    )


def compact_thread_history(
        pool: ConnectionPool[Connection[DictRow]],
        runtime: AppRuntime,
        user_id: str,
        thread_id: str,
) -> CompactThreadResponse:
    threads_service.ensure_thread_belongs_to_user(pool, thread_id, user_id)
    messages_before = runtime.count_thread_messages(user_id, thread_id)

    compacted = runtime.compact_thread(user_id, thread_id)
    if not compacted:
        return CompactThreadResponse(
            thread_id=thread_id,
            compacted=False,
            trigger="manual",
            messages_before=messages_before,
            messages_after=messages_before,
            summary_preview="",
            summary="",
            detail=NOTHING_TO_COMPACT,
        )

    threads_service.touch_thread(pool, thread_id, user_id)
    messages_after = runtime.count_thread_messages(user_id, thread_id)
    summary = runtime.get_compaction_summary(user_id, thread_id) or ""
    return CompactThreadResponse(
        thread_id=thread_id,
        compacted=True,
        trigger="manual",
        messages_before=messages_before,
        messages_after=messages_after,
        summary_preview=summary[:SUMMARY_PREVIEW_LENGTH],
        summary=summary,
        detail="",
    )
