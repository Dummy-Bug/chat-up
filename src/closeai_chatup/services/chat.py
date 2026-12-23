from fastapi import HTTPException, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.agents.runtime import AppRuntime
from closeai_chatup.repositories import threads as threads_repository


def chat_once(
    pool: ConnectionPool[Connection[DictRow]],
    runtime: AppRuntime,
    user_id: str,
    thread_id: str,
    message: str,
) -> str:
    thread = threads_repository.get_thread(pool, thread_id, user_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        )

    return runtime.chat(user_id, thread_id, message)


def get_chat_history(
    pool: ConnectionPool[Connection[DictRow]],
    runtime: AppRuntime,
    user_id: str,
    thread_id: str,
) -> list[dict[str, str]]:
    thread = threads_repository.get_thread(pool, thread_id, user_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        )

    return runtime.get_chat_history(user_id, thread_id)
