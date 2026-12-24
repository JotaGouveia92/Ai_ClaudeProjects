"""Text people paste into a project. The UX researcher works only from this and the brief."""

from uuid import UUID

from studio_persistence import Database, UserScope
from studio_persistence import repositories as repo
from studio_schemas import MAX_PROJECT_MATERIALS, MaterialCreate, ProjectMaterial

from studio_api.errors import ApiError, not_found
from studio_api.services.organizations import require_member


class MaterialService:
    def __init__(self, db: Database, user_id: UUID, org_id: UUID) -> None:
        self._db = db
        self._user_id = user_id
        self._org_id = org_id
        self._scope = UserScope(user_id)

    async def list(self, project_id: UUID) -> list[ProjectMaterial]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            if await repo.get_project(conn, self._org_id, project_id) is None:
                raise not_found("Project")
            return await repo.list_materials(conn, self._org_id, project_id)

    async def add(self, project_id: UUID, request: MaterialCreate) -> ProjectMaterial:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id, write=True)
            if await repo.get_project(conn, self._org_id, project_id) is None:
                raise not_found("Project")
            count = await repo.lock_material_count(conn, self._org_id, project_id)
            if count >= MAX_PROJECT_MATERIALS:
                raise ApiError(
                    409,
                    "too_many_materials",
                    f"A project can hold {MAX_PROJECT_MATERIALS} pieces of material",
                )
            return await repo.add_material(conn, self._org_id, project_id, self._user_id, request)
