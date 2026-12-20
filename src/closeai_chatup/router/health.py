from fastapi import APIRouter

router: APIRouter = APIRouter(prefix="/api")


@router.get("/health", response_model=dict[str, str])
def get_health() -> dict[str, str]:
    return {"status": "ok"}
