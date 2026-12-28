from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.agents.runtime import AppRuntime
from closeai_chatup.configs import Settings
from closeai_chatup.repositories import create_pool, get_user


@lru_cache
def get_pool() -> ConnectionPool[Connection[DictRow]]:
    return create_pool(Settings())


type PoolDep = Annotated[ConnectionPool[Connection[DictRow]], Depends(get_pool)]


@lru_cache
def get_app_runtime() -> AppRuntime:
    return AppRuntime.create_app_runtime(Settings())


type AppRuntimeDep = Annotated[AppRuntime, Depends(get_app_runtime)]


def shutdown_runtime() -> None:
    if get_app_runtime.cache_info().currsize == 0:
        return
    get_app_runtime().close()
    get_app_runtime.cache_clear()


def require_user_id(
    pool: PoolDep, user_id: Annotated[str | None, Header(alias="X-User-Id")] = None
) -> str:
    if user_id is None or user_id.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header required",
        )
    stripped_user_id = user_id.strip()
    if get_user(pool, stripped_user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found. Log in first.",
        )
    return stripped_user_id


type UserIdDep = Annotated[str, Depends(require_user_id)]
