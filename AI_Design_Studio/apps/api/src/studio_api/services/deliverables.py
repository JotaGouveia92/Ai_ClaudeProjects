"""Bringing earlier approved work back, without ever changing what was approved."""

from uuid import UUID

from psycopg.errors import ObjectNotInPrerequisiteState
from studio_persistence import Database, UserScope
from studio_persistence import repositories as repo
from studio_schemas import Artifact, ArtifactRecovery, ArtifactRestore, Role

from studio_api.errors import ApiError, not_found
from studio_api.services.organizations import require_member

RESTORE_ROLES = frozenset({Role.OWNER, Role.ADMIN})

# The database decides, under a lock. These are its reasons, explained to people.
_REFUSALS = {
    "not_approved": "Only an approved version can be restored",
    "decision_pending": "Decide on the version that is waiting for approval first",
    "already_current": "This is already the current approved version",
}


class DeliverableService:
    def __init__(self, db: Database, user_id: UUID, org_id: UUID) -> None:
        self._db = db
        self._user_id = user_id
        self._org_id = org_id
        self._scope = UserScope(user_id)

    async def restore(self, artifact_id: UUID, request: ArtifactRestore) -> Artifact:
        """Copy an approved version into a new one, with a record of who did it and why."""
        try:
            async with self._db.transaction(self._scope) as conn:
                member = await require_member(conn, self._user_id, self._org_id)
                if member.role not in RESTORE_ROLES:
                    raise ApiError(
                        403, "restore_not_allowed", "Only an owner or admin can restore a version"
                    )
                if not await repo.artifact_exists(conn, self._org_id, artifact_id):
                    raise not_found("Deliverable")
                return await repo.restore_approved_version(conn, artifact_id, request.reason)
        except ObjectNotInPrerequisiteState as exc:
            code = exc.diag.message_primary or ""
            if code not in _REFUSALS:
                raise
            raise ApiError(409, code, _REFUSALS[code]) from exc

    async def recoveries(self, project_id: UUID) -> list[ArtifactRecovery]:
        async with self._db.transaction(self._scope) as conn:
            await require_member(conn, self._user_id, self._org_id)
            if await repo.get_project(conn, self._org_id, project_id) is None:
                raise not_found("Project")
            return await repo.list_recoveries(conn, self._org_id, project_id)
