from uuid import UUID

from fastapi import APIRouter
from studio_schemas import Artifact, Organization, OrganizationCreate, Project, ProjectCreate

from studio_api.dependencies import Organizations

router = APIRouter(prefix="/v1/organizations", tags=["organizations"])


@router.get("", operation_id="listOrganizations")
async def list_organizations(service: Organizations) -> list[Organization]:
    return await service.list()


@router.post("", status_code=201, operation_id="createOrganization")
async def create_organization(body: OrganizationCreate, service: Organizations) -> Organization:
    return await service.create(body)


@router.get("/{org_id}/projects", operation_id="listProjects")
async def list_projects(org_id: UUID, service: Organizations) -> list[Project]:
    return await service.list_projects(org_id)


@router.post("/{org_id}/projects", status_code=201, operation_id="createProject")
async def create_project(org_id: UUID, body: ProjectCreate, service: Organizations) -> Project:
    return await service.create_project(org_id, body)


@router.get("/{org_id}/projects/{project_id}", operation_id="getProject")
async def get_project(org_id: UUID, project_id: UUID, service: Organizations) -> Project:
    return await service.get_project(org_id, project_id)


@router.get("/{org_id}/projects/{project_id}/artifacts", operation_id="listArtifacts")
async def list_artifacts(org_id: UUID, project_id: UUID, service: Organizations) -> list[Artifact]:
    return await service.list_artifacts(org_id, project_id)
