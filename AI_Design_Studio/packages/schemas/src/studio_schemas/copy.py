"""The words of the page, section by section."""

from typing import Self

from pydantic import Field, model_validator

from studio_schemas.base import Contract, MediumText, ShortText, Slug


class CopyItem(Contract):
    """One entry of a list inside a section, such as a benefit or a question and its answer."""

    title: ShortText
    text: MediumText


class SectionCopy(Contract):
    # The approved page plan's own id for the section.
    section_id: Slug
    headline: ShortText
    body: str = Field(min_length=1, max_length=2_000)
    items: list[CopyItem] = Field(default_factory=list, max_length=10)
    button: str | None = Field(default=None, min_length=1, max_length=40)
    # Facts only the client can supply. They are asked for, never made up.
    missing_facts: list[MediumText] = Field(default_factory=list, max_length=10)


class PageCopy(Contract):
    """Output of the copywriter. It covers every section of the approved page plan."""

    language: str = Field(pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    page_title: str = Field(min_length=1, max_length=70)
    page_description: str = Field(min_length=1, max_length=170)
    sections: list[SectionCopy] = Field(min_length=1, max_length=14)
    open_questions: list[MediumText] = Field(default_factory=list, max_length=10)

    @model_validator(mode="after")
    def _one_text_per_section(self) -> Self:
        ids = [section.section_id for section in self.sections]
        if len(ids) != len(set(ids)):
            raise ValueError("Each section can have only one text")
        return self
