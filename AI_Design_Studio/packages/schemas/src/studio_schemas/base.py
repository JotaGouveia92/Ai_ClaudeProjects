"""Conventions every contract follows."""

from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator


def _has_null(value: Any) -> bool:
    if isinstance(value, str):
        return "\x00" in value
    return isinstance(value, list) and any(_has_null(v) for v in value)


class Contract(BaseModel):
    """Unknown fields are rejected and instances are immutable."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

    @field_validator("*")
    @classmethod
    def _storable_text(cls, value: Any) -> Any:
        """PostgreSQL cannot store a null character, so refuse it at the boundary."""
        if _has_null(value):
            raise ValueError("Text cannot contain null characters")
        return value


type ShortText = Annotated[str, StringConstraints(min_length=1, max_length=120)]
type MediumText = Annotated[str, StringConstraints(min_length=1, max_length=600)]
type LongText = Annotated[str, StringConstraints(min_length=1, max_length=8_000)]
type Slug = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=3, max_length=48)
]
