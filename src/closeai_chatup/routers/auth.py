from fastapi import APIRouter

from closeai_chatup.schemas import LoginRequest, UserResponse

router: APIRouter = APIRouter(prefix="/api/auth")


@router.post("/login", response_model=UserResponse)
def login(request: LoginRequest) -> UserResponse:
    user_id: str = request.user_id.strip()
    display_name: str = request.display_name.strip()
    return UserResponse(user_id=user_id, display_name=display_name)
