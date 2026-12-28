from typing import Annotated

from fastapi import APIRouter, Path

from closeai_chatup.deps import AppRuntimeDep, UserIdDep
from closeai_chatup.schemas import MemoryByTypeResponse, MemoryListResponse
from closeai_chatup.schemas.api import MemoryType
from closeai_chatup.services import memory as memory_service

router: APIRouter = APIRouter(prefix="/api/memory")


@router.get("", response_model=MemoryListResponse)
def list_memory(user_id: UserIdDep, runtime: AppRuntimeDep) -> MemoryListResponse:
    memories = memory_service.list_memories(runtime, user_id)
    return MemoryListResponse(
        semantic=memories["semantic"],
        episodes=memories["episodes"],
        profile=memories["profile"],
        procedural=memories["procedural"],
    )


@router.get("/{memory_type}", response_model=MemoryByTypeResponse)
def list_memory_by_type(
    memory_type: Annotated[MemoryType, Path()],
    user_id: UserIdDep,
    runtime: AppRuntimeDep,
) -> MemoryByTypeResponse:
    items = memory_service.list_memories_by_type(runtime, user_id, memory_type)
    return MemoryByTypeResponse(memory_type=memory_type, items=items)
