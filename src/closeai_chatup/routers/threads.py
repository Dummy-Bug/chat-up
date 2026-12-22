from typing import Annotated, Any

from fastapi import APIRouter, Path

from closeai_chatup.deps import PoolDep, UserIdDep
from closeai_chatup.schemas import ThreadCreate, ThreadResponse, ThreadUpdate
from closeai_chatup.services import threads as threads_service

router: APIRouter = APIRouter(prefix="/api/threads")


def to_thread_response(row: dict[str, Any]) -> ThreadResponse:
    return ThreadResponse(
        thread_id=row["thread_id"],
        title=row["title"],
        created_at=row["created_at"].isoformat(),
        updated_at=row["updated_at"].isoformat(),
    )


@router.get("", response_model=list[ThreadResponse])
def list_threads(user_id: UserIdDep, pool: PoolDep) -> list[ThreadResponse]:
    rows = threads_service.list_threads(pool, user_id)
    threads: list[ThreadResponse] = []
    for row in rows:
        threads.append(to_thread_response(row))
    return threads


@router.post("", response_model=ThreadResponse)
def create_thread(
    request: ThreadCreate, user_id: UserIdDep, pool: PoolDep
) -> ThreadResponse:
    thread = threads_service.create_thread(pool, user_id, request.title)
    return to_thread_response(thread)


@router.patch("/{thread_id}", response_model=ThreadResponse)
def update_thread(
    thread_id: Annotated[str, Path()],
    request: ThreadUpdate,
    user_id: UserIdDep,
    pool: PoolDep,
) -> ThreadResponse:
    thread = threads_service.update_thread_title(pool, thread_id, user_id, request.title)
    return to_thread_response(thread)
