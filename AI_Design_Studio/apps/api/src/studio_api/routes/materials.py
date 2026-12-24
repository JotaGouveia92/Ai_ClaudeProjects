from uuid import UUID

from fastapi import APIRouter
from studio_schemas import MaterialCreate, ProjectMaterial

from studio_api.dependencies import Materials

router = APIRouter(
    prefix="/v1/organizations/{org_id}/projects/{project_id}/materials", tags=["materials"]
)


@router.get("", operation_id="listMaterials")
async def list_materials(project_id: UUID, service: Materials) -> list[ProjectMaterial]:
    return await service.list(project_id)


@router.post("", status_code=201, operation_id="addMaterial")
async def add_material(
    project_id: UUID, body: MaterialCreate, service: Materials
) -> ProjectMaterial:
    return await service.add(project_id, body)
