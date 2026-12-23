from typing import Any

from fastapi import APIRouter

from closeai_chatup.deps import PoolDep
from closeai_chatup.schemas import LoginRequest, UserResponse
from closeai_chatup.services.users import login_user

router: APIRouter = APIRouter(prefix="/api/auth")


def to_user_response(user: dict[str, Any]) -> UserResponse:
    return UserResponse(user_id=user["user_id"], display_name=user["display_name"])


@router.post("/login", response_model=UserResponse)
def login(request: LoginRequest, pool: PoolDep) -> UserResponse:
    user_id: str = request.user_id.strip()
    display_name: str = request.display_name.strip()
    user = login_user(pool, user_id, display_name)
    return to_user_response(user)
