from typing import Any
from uuid import uuid4

from fastapi import HTTPException, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.repositories import threads as threads_repository


def list_threads(
    pool: ConnectionPool[Connection[DictRow]], user_id: str
) -> list[dict[str, Any]]:
    return threads_repository.list_threads(pool, user_id)


def create_thread(
    pool: ConnectionPool[Connection[DictRow]], user_id: str, title: str
) -> dict[str, Any]:
    thread_id = str(uuid4())
    try:
        thread = threads_repository.create_thread(pool, thread_id, user_id, title)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    if thread is None:
        raise RuntimeError("Thread could not be created.")
    return thread


def update_thread_title(
    pool: ConnectionPool[Connection[DictRow]],
    thread_id: str,
    user_id: str,
    title: str,
) -> dict[str, Any]:
    try:
        thread = threads_repository.update_thread_title(pool, thread_id, user_id, title)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        )
    return thread


def ensure_thread_belongs_to_user(
    pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str
) -> None:
    thread = threads_repository.get_thread(pool, thread_id, user_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        )


def touch_thread(
    pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str
) -> None:
    threads_repository.touch_thread(pool, thread_id, user_id)
