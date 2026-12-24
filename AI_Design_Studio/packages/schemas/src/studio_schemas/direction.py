"""A project's visual direction, as values for the design system's own token names."""

from enum import StrEnum
from typing import Annotated, Self

from pydantic import Field, StringConstraints, model_validator

from studio_schemas.base import Contract, MediumText, ShortText, Slug
from studio_schemas.research import TraceabilityReference

type HexColor = Annotated[str, StringConstraints(pattern=r"^#[0-9a-f]{6}$")]


class ThemeColors(Contract):
    """Each field is a colour token in tokens.json, with `_` for `-`. No other name exists.

    Status colours (attention, success, destructive) keep the design system's values.
    """

    background: HexColor
    foreground: HexColor
    surface: HexColor
    muted: HexColor
    muted_foreground: HexColor
    border: HexColor
    input: HexColor
    primary: HexColor
    primary_foreground: HexColor
    ring: HexColor
    # For areas that should stand out from the buttons. Without a pair of its own, a client's
    # accent is its primary colour, as in every direction stored before the pair existed.
    accent: HexColor | None = None
    accent_foreground: HexColor | None = None
    # One more strong colour, for a client whose page is built from blocks of colour.
    second: HexColor | None = None
    second_foreground: HexColor | None = None

    @model_validator(mode="after")
    def _whole_pairs(self) -> Self:
        if (self.accent is None) is not (self.accent_foreground is None):
            raise ValueError("Give accent and accent_foreground together, or neither")
        if (self.second is None) is not (self.second_foreground is None):
            raise ValueError("Give second and second_foreground together, or neither")
        return self


# Text and controls that must stay readable, with the WCAG AA minimum for each.
_CONTRAST = (
    ("foreground", "background", 4.5),
    ("foreground", "surface", 4.5),
    ("foreground", "muted", 4.5),
    ("muted_foreground", "background", 4.5),
    ("muted_foreground", "surface", 4.5),
    ("muted_foreground", "muted", 4.5),
    ("primary", "background", 4.5),
    ("primary", "surface", 4.5),
    ("primary_foreground", "primary", 4.5),
    ("accent_foreground", "accent", 4.5),
    ("second_foreground", "second", 4.5),
    ("input", "surface", 3.0),
    ("ring", "background", 3.0),
    ("ring", "surface", 3.0),
    ("ring", "muted", 3.0),
)


def _luminance(color: str) -> float:
    def channel(start: int) -> float:
        value = int(color[start : start + 2], 16) / 255
        return value / 12.92 if value <= 0.04045 else float(((value + 0.055) / 1.055) ** 2.4)

    return 0.2126 * channel(1) + 0.7152 * channel(3) + 0.0722 * channel(5)


def contrast_ratio(one: str, other: str) -> float:
    high, low = sorted((_luminance(one), _luminance(other)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class FontFamily(StrEnum):
    """Families the studio serves itself, or that every visitor already has.

    All are free for commercial use: the served ones have the SIL Open Font License.
    """

    INSTRUMENT_SANS = "instrument_sans"
    SYSTEM_SANS = "system_sans"
    SYSTEM_SERIF = "system_serif"
    ARCHIVO = "archivo"
    ARCHIVO_WIDE = "archivo_wide"
    BRICOLAGE = "bricolage"
    FIGTREE = "figtree"
    FRAUNCES = "fraunces"
    KARLA = "karla"
    LITERATA = "literata"
    MANROPE = "manrope"
    NEWSREADER = "newsreader"
    NUNITO_SANS = "nunito_sans"
    SORA = "sora"
    SOURCE_SERIF = "source_serif"
    WORK_SANS = "work_sans"


class Density(StrEnum):
    """How much room the page gives its content. The design system holds the sizes."""

    COMPACT = "compact"
    REGULAR = "regular"
    AIRY = "airy"


class Intensity(StrEnum):
    """How loud the page is. Bold headlines grow to the width of the screen."""

    CALM = "calm"
    BOLD = "bold"


class HeadingCase(StrEnum):
    NATURAL = "natural"
    CAPITALS = "capitals"


class ComponentStyle(StrEnum):
    """The shape of buttons and cards. The design system holds what each one means."""

    STRAIGHT = "straight"
    SOFT = "soft"
    ROUND = "round"
    MARKED = "marked"


class Motif(StrEnum):
    """A drawing of the design system, made in the client's colours."""

    ARCS = "arcs"
    BLOCKS = "blocks"
    LEAVES = "leaves"
    LETTER = "letter"
    ROUTES = "routes"
    STRIPES = "stripes"
    VESSELS = "vessels"
    WAVES = "waves"
    WHEEL = "wheel"


class TextSizes(Contract):
    """In rem."""

    base: float = Field(ge=1, le=1.25)
    lg: float = Field(ge=1.125, le=1.75)
    xl: float = Field(ge=1.5, le=2.5)
    xxl: float = Field(ge=2, le=4.5)

    @model_validator(mode="after")
    def _ascending(self) -> Self:
        if not self.base < self.lg < self.xl < self.xxl:
            raise ValueError("Text sizes must grow from base to lg, xl and xxl")
        return self


class CornerRadius(Contract):
    """In pixels."""

    sm: int = Field(ge=0, le=16)
    md: int = Field(ge=0, le=24)
    lg: int = Field(ge=0, le=40)

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if not self.sm <= self.md <= self.lg:
            raise ValueError("Corners must not shrink from sm to md and lg")
        return self


class ProjectTokens(Contract):
    light: ThemeColors
    dark: ThemeColors
    heading_font: FontFamily
    body_font: FontFamily
    text: TextSizes
    radius: CornerRadius
    density: Density = Density.REGULAR
    # Left out, each of these keeps the look of the directions stored before it existed.
    intensity: Intensity = Intensity.CALM
    heading_case: HeadingCase = HeadingCase.NATURAL
    components: ComponentStyle | None = None
    motif: Motif | None = None

    def contrast_problems(self) -> list[str]:
        """Every pair that is too hard to read, in either theme."""
        found = []
        for theme, colors in (("light", self.light), ("dark", self.dark)):
            for front, back, minimum in _CONTRAST:
                pair = getattr(colors, front), getattr(colors, back)
                if None in pair:
                    continue
                ratio = contrast_ratio(*pair)
                if ratio < minimum:
                    found.append(
                        f"{theme}: {front} on {back} is {ratio:.2f}, needs at least {minimum}"
                    )
        return found


class DesignPrinciple(Contract):
    title: ShortText
    rule: MediumText
    traceability: list[TraceabilityReference] = Field(min_length=1, max_length=10)


class VisualDirection(Contract):
    """Output of the art director.

    Its tokens are one project's values for the design system template (docs/adr/0013). They never
    reach the studio's own interface or another project.
    """

    concept: MediumText
    mood: list[ShortText] = Field(min_length=1, max_length=5)
    principles: list[DesignPrinciple] = Field(min_length=1, max_length=8)
    spacing: MediumText
    imagery: list[MediumText] = Field(min_length=1, max_length=8)
    avoid: list[MediumText] = Field(default_factory=list, max_length=8)
    tokens: ProjectTokens
    # The library's starting point these values grew from, if any.
    starting_point: Slug | None = None
    open_questions: list[MediumText] = Field(default_factory=list, max_length=10)
