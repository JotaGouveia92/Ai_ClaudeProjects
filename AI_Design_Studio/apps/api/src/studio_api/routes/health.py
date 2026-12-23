from fastapi import APIRouter

from studio_api.dependencies import DatabaseDep
from studio_api.errors import ApiError

router = APIRouter(tags=["health"])


@router.get("/healthz", operation_id="liveness")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz", operation_id="readiness")
async def readiness(db: DatabaseDep) -> dict[str, str]:
    try:
        await db.ping()
    except Exception as exc:
        raise ApiError(503, "database_unavailable", "Database is unavailable") from exc
    return {"status": "ready"}
