import pytest
from pydantic import ValidationError
from studio_schemas import ApprovalDecision, AudienceSegment, OrganizationCreate, ProjectBrief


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
