from typing import Any

from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool


def create_user(
    pool: ConnectionPool[Connection[DictRow]], user_id: str, display_name: str
) -> dict[str, Any] | None:
    stripped_user_id = user_id.strip()
    if not stripped_user_id:
        raise ValueError("User id cannot be empty.")

    insert_query = """
        INSERT INTO chatup_users (user_id, display_name)
        VALUES (%s, %s)
        ON CONFLICT (user_id) DO NOTHING
    """
    select_query = """
        SELECT user_id, display_name, created_at
        FROM chatup_users
        WHERE user_id = %s
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(insert_query, (stripped_user_id, display_name))
        cursor.execute(select_query, (stripped_user_id,))
        return cursor.fetchone()


def get_user(pool: ConnectionPool[Connection[DictRow]], user_id: str) -> dict[str, Any] | None:
    query = """
        SELECT user_id, display_name, created_at
        FROM chatup_users
        WHERE user_id = %s
    """
    with pool.connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, (user_id,))
        return cursor.fetchone()
