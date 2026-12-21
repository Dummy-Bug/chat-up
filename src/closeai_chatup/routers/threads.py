from fastapi import APIRouter

from closeai_chatup.deps import UserIdDep
from closeai_chatup.schemas import ThreadResponse

router: APIRouter = APIRouter(prefix="/api/threads")


@router.get("", response_model=list[ThreadResponse])
def list_threads(user_id: UserIdDep) -> list[ThreadResponse]:
    return []
