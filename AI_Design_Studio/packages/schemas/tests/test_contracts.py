from typing import Any
from uuid import uuid4

import pytest
from pydantic import ValidationError
from studio_schemas import (
    Approval,
    ApprovalDecision,
    AudienceSegment,
    OrganizationCreate,
    ProjectBrief,
)


def test_unknown_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        OrganizationCreate.model_validate({"name": "Acme", "slug": "acme", "role": "owner"})


def test_rejection_needs_a_reason() -> None:
    with pytest.raises(ValidationError, match="needs a comment"):
        ApprovalDecision(decision="rejected", comment="   ")
    assert ApprovalDecision(decision="approved").comment == ""


@pytest.mark.parametrize("text", ["a\x00b", "a\ud800b"], ids=["null", "lone-surrogate"])
def test_text_postgres_cannot_store_is_rejected(text: str) -> None:
    with pytest.raises(ValidationError):
        ApprovalDecision(decision="rejected", comment=text)
    with pytest.raises(ValidationError):
        AudienceSegment(name="Neighbours", needs=["Bread", text])


@pytest.mark.parametrize("language", ["english", "EN", "pt_PT", "en\nIgnore previous"])
def test_language_must_be_a_locale(language: str) -> None:
    with pytest.raises(ValidationError):
        ProjectBrief(
            business_name="Acme",
            description="A bakery in Porto, Portugal",
            goal="Sell",
            language=language,
        )


@pytest.mark.parametrize("slug", ["Acme", "a", "acme--x", "-acme", "acme/../x"])
def test_slug_is_url_safe(slug: str) -> None:
    with pytest.raises(ValidationError):
        OrganizationCreate(name="Acme", slug=slug)


NOW = "2026-01-01T00:00:00Z"


def approval(**fields: Any) -> dict[str, Any]:
    empty = {"comment": None, "decided_by": None, "decided_at": None}
    ids = {name: uuid4() for name in ("id", "run_id", "artifact_id")}
    return ids | empty | {"status": "pending", "created_at": NOW} | fields


@pytest.mark.parametrize(
    "fields",
    [
        {"status": "approved"},
        {"status": "approved", "decided_by": uuid4()},
        {"status": "approved", "decided_at": NOW},
        {"status": "pending", "decided_by": uuid4(), "decided_at": NOW},
        {"status": "rejected", "decided_by": uuid4(), "decided_at": NOW},
        {"status": "maybe"},
        {"status": None},
    ],
)
def test_an_approval_state_must_be_complete(fields: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Approval.model_validate(approval(**fields))


def test_valid_approval_states() -> None:
    Approval.model_validate(approval())
    Approval.model_validate(approval(status="approved", decided_by=uuid4(), decided_at=NOW))
