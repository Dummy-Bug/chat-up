from fastapi import APIRouter

from closeai_chatup.deps import UserIdDep
from closeai_chatup.schemas import MemoryListResponse

router: APIRouter = APIRouter(prefix="/api/memory")


@router.get("", response_model=MemoryListResponse)
def list_memory(user_id: UserIdDep) -> MemoryListResponse:
    return MemoryListResponse(semantic=[], episodes=[], profile=[], procedural=[])
