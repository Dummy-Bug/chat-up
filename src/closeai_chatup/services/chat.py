from typing import Iterator

from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableConfig
from langgraph.types import StateSnapshot
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.agents.runtime import AppRuntime
from closeai_chatup.agents.streaming import iter_chat_sse_events
from closeai_chatup.agents.utils import build_chat_config
from closeai_chatup.schemas import CompactionSummaryResponse
from closeai_chatup.services import threads as threads_service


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
        snapshot: StateSnapshot = runtime.agent.get_state(config)
        messages: list[BaseMessage] = snapshot.values.get("messages", []) if snapshot.values else []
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
