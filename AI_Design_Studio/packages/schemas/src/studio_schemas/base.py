"""Conventions every contract follows."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class Contract(BaseModel):
    """Unknown fields are rejected and instances are immutable."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


type ShortText = Annotated[str, StringConstraints(min_length=1, max_length=120)]
type MediumText = Annotated[str, StringConstraints(min_length=1, max_length=600)]
type LongText = Annotated[str, StringConstraints(min_length=1, max_length=8_000)]
type Slug = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=3, max_length=48)
]
