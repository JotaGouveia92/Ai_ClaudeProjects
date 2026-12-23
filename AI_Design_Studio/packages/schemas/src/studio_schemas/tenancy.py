from datetime import datetime
from enum import StrEnum
from uuid import UUID

from studio_schemas.base import Contract, ShortText, Slug


class Role(StrEnum):
    """What a member may do. The same rules are enforced again by database policies."""

    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


WRITE_ROLES = frozenset({Role.OWNER, Role.ADMIN, Role.EDITOR})


class OrganizationCreate(Contract):
    name: ShortText
    slug: Slug


class Organization(Contract):
    id: UUID
    name: str
    slug: str
    role: Role
    created_at: datetime


class ProjectCreate(Contract):
    name: ShortText


class Project(Contract):
    id: UUID
    organization_id: UUID
    name: str
    created_at: datetime
