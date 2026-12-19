from fastapi import APIRouter

router: APIRouter = APIRouter(prefix="/api")


@router.get("/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}
