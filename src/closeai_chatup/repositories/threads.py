from typing import Any

from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool


def list_threads(pool: ConnectionPool[Connection[DictRow]], user_id: str) -> list[dict[str, Any]]:
    query = """
        SELECT thread_id, title, created_at, updated_at
        FROM chatup_threads
        WHERE user_id = %s
        ORDER BY updated_at DESC
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, (user_id,))
        return cursor.fetchall()


def create_thread(
        pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str, title: str
) -> dict[str, Any] | None:
    stripped_title = title.strip()
    if not stripped_title:
        raise ValueError("Title cannot be empty.")

    insert_query = """
        INSERT INTO chatup_threads (thread_id, user_id, title)
        VALUES (%s, %s, %s)
        ON CONFLICT (thread_id) DO NOTHING
    """
    select_query = """
        SELECT thread_id, title, created_at, updated_at
        FROM chatup_threads
        WHERE thread_id = %s AND user_id = %s
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(insert_query, (thread_id, user_id, stripped_title))
        cursor.execute(select_query, (thread_id, user_id))
        return cursor.fetchone()


def update_thread_title(
        pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str, title: str
) -> dict[str, Any] | None:
    stripped_title = title.strip()
    if not stripped_title:
        raise ValueError("Title cannot be empty.")

    query = """
        UPDATE chatup_threads
        SET title = %s, updated_at = now()
        WHERE thread_id = %s AND user_id = %s
        RETURNING thread_id, title, created_at, updated_at
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, (stripped_title, thread_id, user_id))
        return cursor.fetchone()


def touch_thread(pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str) -> None:
    query = """
        UPDATE chatup_threads
        SET updated_at = now()
        WHERE thread_id = %s AND user_id = %s
    """
    with pool.connection() as connection:
        connection.execute(query, (thread_id, user_id))


def get_thread(
    pool: ConnectionPool[Connection[DictRow]], thread_id: str, user_id: str
) -> dict[str, Any] | None:
    query = """
        SELECT thread_id, title, created_at, updated_at
        FROM chatup_threads
        WHERE thread_id = %s AND user_id = %s
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, (thread_id, user_id))
        return cursor.fetchone()
