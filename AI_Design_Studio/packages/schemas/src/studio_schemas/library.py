"""The studio's library of ready-made looks, to start from and adapt to one client.

`design_library.json` is the only copy: the agents, the web app and the tests all read it.
"""

from pathlib import Path
from typing import Self

from pydantic import Field, model_validator

from studio_schemas.base import Contract, MediumText, ShortText, Slug
from studio_schemas.direction import (
    ComponentStyle,
    CornerRadius,
    Density,
    FontFamily,
    HeadingCase,
    Intensity,
    Motif,
    ProjectTokens,
    TextSizes,
    ThemeColors,
)


class Palette(Contract):
    id: Slug
    name: ShortText
    intensity: Intensity
    light: ThemeColors
    dark: ThemeColors


class FontPairing(Contract):
    id: Slug
    name: ShortText
    heading_font: FontFamily
    body_font: FontFamily
    heading_case: HeadingCase
    character: ShortText


class ComponentSet(Contract):
    id: ComponentStyle
    name: ShortText
    radius: CornerRadius


class StartingPoint(Contract):
    """A complete look for a kind of business. It names parts of the library."""

    id: Slug
    name: ShortText
    suits: MediumText
    intensity: Intensity
    palette: Slug
    fonts: Slug
    components: ComponentStyle
    motif: Motif | None
    density: Density
    text: TextSizes


class DesignLibrary(Contract):
    palettes: list[Palette] = Field(min_length=1)
    fonts: list[FontPairing] = Field(min_length=1)
    components: list[ComponentSet] = Field(min_length=1)
    starting_points: list[StartingPoint] = Field(min_length=1)

    @model_validator(mode="after")
    def _known_parts(self) -> Self:
        for point in self.starting_points:
            self.tokens(point)
        return self

    def tokens(self, point: StartingPoint) -> ProjectTokens:
        """The values a client would have if nothing were adapted."""
        try:
            palette = next(p for p in self.palettes if p.id == point.palette)
            fonts = next(f for f in self.fonts if f.id == point.fonts)
            components = next(c for c in self.components if c.id == point.components)
        except StopIteration:
            raise ValueError(f"{point.id} names a part the library does not have") from None
        return ProjectTokens(
            light=palette.light,
            dark=palette.dark,
            heading_font=fonts.heading_font,
            body_font=fonts.body_font,
            heading_case=fonts.heading_case,
            text=point.text,
            radius=components.radius,
            density=point.density,
            intensity=point.intensity,
            components=components.id,
            motif=point.motif,
        )


DESIGN_LIBRARY = DesignLibrary.model_validate_json(
    Path(__file__).with_name("design_library.json").read_text("utf-8")
)
