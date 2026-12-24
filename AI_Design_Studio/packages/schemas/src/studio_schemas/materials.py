"""Text a person pastes into a project for the UX researcher to work from."""

from datetime import datetime
from uuid import UUID

from studio_schemas.base import Contract, LongText, ShortText

MAX_PROJECT_MATERIALS = 20
"""As many as the UX researcher accepts at once."""


class MaterialCreate(Contract):
    source_label: ShortText
    content: LongText


class ProjectMaterial(Contract):
    id: UUID
    project_id: UUID
    source_label: ShortText
    content: LongText
    created_at: datetime
