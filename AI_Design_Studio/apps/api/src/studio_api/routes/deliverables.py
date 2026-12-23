from uuid import UUID

from fastapi import APIRouter
from studio_schemas import Artifact, ArtifactRecovery, ArtifactRestore

from studio_api.dependencies import Deliverables

router = APIRouter(prefix="/v1/organizations/{org_id}", tags=["deliverables"])


@router.post(
    "/artifacts/{artifact_id}/restore", status_code=201, operation_id="restoreArtifactVersion"
)
async def restore_artifact_version(
    artifact_id: UUID, body: ArtifactRestore, service: Deliverables
) -> Artifact:
    return await service.restore(artifact_id, body)


@router.get("/projects/{project_id}/recoveries", operation_id="listArtifactRecoveries")
async def list_artifact_recoveries(
    project_id: UUID, service: Deliverables
) -> list[ArtifactRecovery]:
    return await service.recoveries(project_id)
