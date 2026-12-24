from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from studio_persistence import Database

from studio_api.auth import CurrentUser
from studio_api.services.deliverables import DeliverableService
from studio_api.services.materials import MaterialService
from studio_api.services.organizations import OrganizationService
from studio_api.services.runs import RunService


def _database(request: Request) -> Database:
    db: Database = request.app.state.db
    return db


DatabaseDep = Annotated[Database, Depends(_database)]


def _organizations(db: DatabaseDep, user_id: CurrentUser) -> OrganizationService:
    return OrganizationService(db, user_id)


def _runs(db: DatabaseDep, user_id: CurrentUser, org_id: UUID) -> RunService:
    return RunService(db, user_id, org_id)


def _deliverables(db: DatabaseDep, user_id: CurrentUser, org_id: UUID) -> DeliverableService:
    return DeliverableService(db, user_id, org_id)


def _materials(db: DatabaseDep, user_id: CurrentUser, org_id: UUID) -> MaterialService:
    return MaterialService(db, user_id, org_id)


Deliverables = Annotated[DeliverableService, Depends(_deliverables)]
Materials = Annotated[MaterialService, Depends(_materials)]
Organizations = Annotated[OrganizationService, Depends(_organizations)]
Runs = Annotated[RunService, Depends(_runs)]
