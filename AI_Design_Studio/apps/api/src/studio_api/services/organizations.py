import builtins
from uuid import UUID

from psycopg.errors import ProgramLimitExceeded, UniqueViolation
from studio_persistence import Database, UserScope
from studio_persistence import repositories as repo
from studio_persistence.database import Connection
from studio_schemas import (
    WRITE_ROLES,
    Artifact,
    Organization,
    OrganizationCreate,
    Project,
    ProjectCreate,
)

from studio_api.errors import ApiError, not_found


async def require_member(
    conn: Connection, user_id: UUID, org_id: UUID, *, write: bool = False
) -> Organization:
    """Clear errors for people. The database enforces the same rule on its own."""
    organization = await repo.get_organization(conn, user_id, org_id)
    if organization is None:
        raise not_found("Organization")
    if write and organization.role not in WRITE_ROLES:
        raise ApiError(
            403, "read_only_role", "Your role can view this organization but not edit it"
        )
    return organization


class OrganizationService:
    def __init__(self, db: Database, user_id: UUID) -> None:
        self._db = db
        self._user_id = user_id
        self._scope = UserScope(user_id)

    async def list(self) -> list[Organization]:
        async with self._db.transaction(self._scope) as conn:
            return await repo.list_organizations(conn, self._user_id)

    async def create(self, request: OrganizationCreate) -> Organization:
        try:
            async with self._db.transaction(self._scope) as conn:
                org_id = await repo.create_organization(conn, request.name, request.slug)
                return await require_member(conn, self._user_id, org_id)
        except UniqueViolation as exc:
            raise ApiError(409, "slug_taken", "That address is already in use") from exc
        except ProgramLimitExceeded as exc:
            raise ApiError(
                403,
                "organization_limit_reached",
                "You already own the maximum number of organizations",
            ) from exc

    async def list_projects(self, org_id: UUID) -> builtins.list[Project]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, org_id)
            return await repo.list_projects(conn, org_id)

    async def create_project(self, org_id: UUID, request: ProjectCreate) -> Project:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, org_id, write=True)
            return await repo.create_project(conn, org_id, request.name, self._user_id)

    async def get_project(self, org_id: UUID, project_id: UUID) -> Project:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, org_id)
            project = await repo.get_project(conn, org_id, project_id)
        if project is None:
            raise not_found("Project")
        return project

    async def list_artifacts(self, org_id: UUID, project_id: UUID) -> builtins.list[Artifact]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, org_id)
            if await repo.get_project(conn, org_id, project_id) is None:
                raise not_found("Project")
            return await repo.list_artifacts(conn, org_id, project_id)
