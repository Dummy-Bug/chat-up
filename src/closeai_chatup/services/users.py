from typing import Any

from fastapi import HTTPException, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.repositories import threads as threads_repository
from closeai_chatup.repositories import users as users_repository

DEFAULT_THREAD_TITLE: str = "Main chat"


def login_user(
    pool: ConnectionPool[Connection[DictRow]], user_id: str, display_name: str
) -> dict[str, Any]:
    try:
        user = users_repository.create_user(pool, user_id, display_name)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    if user is None:
        raise RuntimeError("User could not be created.")

    default_thread_id = f"{user_id}:main"
    threads_repository.create_thread(pool, default_thread_id, user_id, DEFAULT_THREAD_TITLE)

    return user
