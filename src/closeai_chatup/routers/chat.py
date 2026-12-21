from typing import Annotated

from fastapi import APIRouter, Path

from closeai_chatup.deps import UserIdDep
from closeai_chatup.schemas import MessageResponse

router: APIRouter = APIRouter(prefix="/api/threads")


@router.get("/{thread_id}/messages", response_model=MessageResponse)
def list_thread_messages(
    thread_id: Annotated[str, Path()],
    user_id: UserIdDep,
) -> MessageResponse:
    return MessageResponse(thread_id=thread_id, messages=[])
