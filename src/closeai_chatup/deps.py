from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.configs import Settings
from closeai_chatup.repositories import create_pool


def require_user_id(user_id: Annotated[str | None, Header(alias="X-User-Id")] = None) -> str:
    if user_id is None or user_id.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header required",
        )
    return user_id.strip()


type UserIdDep = Annotated[str, Depends(require_user_id)]


@lru_cache
def get_pool() -> ConnectionPool[Connection[DictRow]]:
    return create_pool(Settings())


type PoolDep = Annotated[ConnectionPool[Connection[DictRow]], Depends(get_pool)]
