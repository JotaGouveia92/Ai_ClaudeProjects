"""How one page is put together from the design system template. No other section exists."""

from enum import StrEnum
from typing import Self

from pydantic import Field, model_validator

from studio_schemas.base import Contract, MediumText, ShortText, Slug


class SectionBlock(StrEnum):
    """A section of the template and one of its versions, as named in the design system."""

    HERO_CENTRED = "hero.centred"
    HERO_SPLIT = "hero.split"
    HERO_BOLD = "hero.bold"
    HERO_ASIDE = "hero.aside"
    HERO_WIDE = "hero.wide"
    HERO_MOSAIC = "hero.mosaic"
    HERO_FRAME = "hero.frame"
    HERO_STAIRS = "hero.stairs"
    HERO_BETWEEN = "hero.between"
    HERO_WOVEN = "hero.woven"
    HERO_SLANT = "hero.slant"
    HERO_DIVIDE = "hero.divide"
    HERO_ARCH = "hero.arch"
    HERO_SEAL = "hero.seal"
    HERO_POSTER = "hero.poster"
    HERO_HALVES = "hero.halves"
    HERO_STAGE = "hero.stage"
    HERO_SHELF = "hero.shelf"
    OFFER_CARDS = "offer.cards"
    OFFER_ROWS = "offer.rows"
    OFFER_PICTURES = "offer.pictures"
    OFFER_MOSAIC = "offer.mosaic"
    OFFER_LEADING = "offer.leading"
    OFFER_STRIP = "offer.strip"
    OFFER_FOLDED = "offer.folded"
    OFFER_INDEX = "offer.index"
    OFFER_BLOCKS = "offer.blocks"
    OFFER_SHOWCASE = "offer.showcase"
    STEPS_COLUMNS = "steps.columns"
    STEPS_PATH = "steps.path"
    STEPS_NUMBERS = "steps.numbers"
    ABOUT_PORTRAIT = "about.portrait"
    ABOUT_STATEMENT = "about.statement"
    ABOUT_PEOPLE = "about.people"
    FACTS_ROW = "facts.row"
    FACTS_BESIDE = "facts.beside"
    PROOF_CARDS = "proof.cards"
    PROOF_SINGLE = "proof.single"
    PROOF_PORTRAITS = "proof.portraits"
    GALLERY_GRID = "gallery.grid"
    GALLERY_FEATURE = "gallery.feature"
    GALLERY_STRIP = "gallery.strip"
    PRICING_CARDS = "pricing.cards"
    PRICING_LIST = "pricing.list"
    QUESTIONS_FOLDED = "questions.folded"
    QUESTIONS_OPEN = "questions.open"
    CONTACT_BOLD = "contact.bold"
    CONTACT_DETAILS = "contact.details"

    @property
    def section(self) -> str:
        return self.value.partition(".")[0]


class HeaderBlock(StrEnum):
    INLINE = "header.inline"
    CENTRED = "header.centred"


class FooterBlock(StrEnum):
    LINE = "footer.line"
    COLUMNS = "footer.columns"


class Tone(StrEnum):
    """What a section stands on. The client's approved colours decide how each one looks."""

    PAGE = "page"
    SURFACE = "surface"
    MUTED = "muted"
    PRIMARY = "primary"
    ACCENT = "accent"
    SECOND = "second"
    INVERSE = "inverse"


class Align(StrEnum):
    START = "start"
    CENTRE = "centre"


class PictureSide(StrEnum):
    START = "start"
    END = "end"


class HeadingSize(StrEnum):
    REGULAR = "regular"
    LARGE = "large"
    HUGE = "huge"


class Adjustment(StrEnum):
    """An option that only some blocks have. Tone and heading size work on every block."""

    ALIGN = "align"
    COLUMNS = "columns"
    PICTURE_SIDE = "picture_side"


class SectionOption(Contract):
    """What a designer needs to know to choose a block. Every block shows headline, text and button.

    `items` says that the block shows a list and needs one. The web app's tests check these facts
    against the sections themselves.
    """

    block: SectionBlock
    use: MediumText
    items: bool
    # Only for a direction whose intensity is bold.
    bold: bool = False
    min_pictures: int = Field(default=0, ge=0)
    max_pictures: int = Field(default=0, ge=0)
    adjustments: list[Adjustment] = Field(default_factory=list)


_A = Adjustment
_BOLD = {
    SectionBlock.HERO_POSTER,
    SectionBlock.HERO_HALVES,
    SectionBlock.HERO_STAGE,
    SectionBlock.HERO_SHELF,
    SectionBlock.OFFER_INDEX,
    SectionBlock.OFFER_BLOCKS,
    SectionBlock.OFFER_SHOWCASE,
    SectionBlock.STEPS_NUMBERS,
}
_ADJUSTMENTS = {
    SectionBlock.HERO_SPLIT: [_A.PICTURE_SIDE],
    SectionBlock.HERO_BOLD: [_A.ALIGN],
    SectionBlock.HERO_WIDE: [_A.ALIGN],
    SectionBlock.HERO_MOSAIC: [_A.PICTURE_SIDE],
    SectionBlock.HERO_SEAL: [_A.PICTURE_SIDE],
    SectionBlock.HERO_HALVES: [_A.PICTURE_SIDE],
    SectionBlock.HERO_STAGE: [_A.ALIGN],
    SectionBlock.HERO_SHELF: [_A.ALIGN],
    SectionBlock.OFFER_BLOCKS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.OFFER_SHOWCASE: [_A.ALIGN],
    SectionBlock.STEPS_NUMBERS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.OFFER_CARDS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.OFFER_ROWS: [_A.ALIGN],
    SectionBlock.OFFER_PICTURES: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.OFFER_MOSAIC: [_A.ALIGN],
    SectionBlock.OFFER_LEADING: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.OFFER_STRIP: [_A.COLUMNS],
    SectionBlock.OFFER_FOLDED: [_A.ALIGN],
    SectionBlock.FACTS_ROW: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.PROOF_PORTRAITS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.GALLERY_STRIP: [_A.ALIGN],
    SectionBlock.STEPS_COLUMNS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.ABOUT_PORTRAIT: [_A.PICTURE_SIDE],
    SectionBlock.ABOUT_PEOPLE: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.PROOF_CARDS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.GALLERY_GRID: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.GALLERY_FEATURE: [_A.ALIGN],
    SectionBlock.PRICING_CARDS: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.QUESTIONS_OPEN: [_A.ALIGN, _A.COLUMNS],
    SectionBlock.CONTACT_BOLD: [_A.ALIGN],
}


def _option(block: SectionBlock, use: str, items: bool = False, *pictures: int) -> SectionOption:
    low, high = pictures or (0, 0)
    return SectionOption(
        block=block,
        use=use,
        items=items,
        min_pictures=low,
        max_pictures=high,
        bold=block in _BOLD,
        adjustments=_ADJUSTMENTS.get(block, []),
    )


_B = SectionBlock
SECTION_CATALOG = (
    _option(_B.HERO_CENTRED, "Opening in words alone, centred. For a short, strong headline."),
    _option(_B.HERO_SPLIT, "Opening with words beside one picture.", False, 1, 1),
    _option(_B.HERO_BOLD, "Opening on the main colour. The loudest start, with no picture."),
    _option(_B.HERO_ASIDE, "Opening with a large headline and its text at the side. Calm."),
    _option(_B.HERO_WIDE, "Opening in words above one wide picture.", False, 1, 1),
    _option(_B.HERO_MOSAIC, "Opening with words beside three pictures.", False, 3, 3),
    _option(_B.HERO_FRAME, "Opening inside a line that the headline interrupts.", False, 1, 1),
    _option(_B.HERO_STAIRS, "Opening above three pictures that rise like steps.", False, 3, 3),
    _option(_B.HERO_BETWEEN, "Opening with words between two tall pictures.", False, 2, 2),
    _option(_B.HERO_WOVEN, "Opening headline with two small pictures in its line.", False, 2, 2),
    _option(
        _B.HERO_SLANT, "Opening beside one picture cut at an angle. Has movement.", False, 1, 1
    ),
    _option(
        _B.HERO_DIVIDE, "Opening parted by a line, with two overlapping pictures.", False, 2, 2
    ),
    _option(_B.HERO_ARCH, "Opening above one picture in a half circle. Friendly.", False, 1, 1),
    _option(_B.HERO_SEAL, "Opening beside a tall picture with the brand's letter.", False, 1, 1),
    _option(_B.HERO_POSTER, "Opening as a poster on the main colour, with the client's drawing."),
    _option(_B.HERO_HALVES, "Opening in halves: words, and a picture or the drawing.", False, 0, 1),
    _option(_B.HERO_STAGE, "Opening in words above the client's drawing at full width."),
    _option(_B.HERO_SHELF, "Opening headline above a full-width row of pictures.", False, 2, 4),
    _option(_B.OFFER_CARDS, "Products, services or benefits as cards of equal weight.", True),
    _option(_B.OFFER_ROWS, "Products, services or benefits as rows, for longer texts.", True),
    _option(_B.OFFER_PICTURES, "Things worth seeing. Takes one picture per item.", True, 1, 8),
    _option(_B.OFFER_MOSAIC, "Features as tiles of two sizes, the first one largest.", True),
    _option(_B.OFFER_LEADING, "Cards where the first item matters most and stands out.", True),
    _option(_B.OFFER_STRIP, "Short facts in one quiet card, best right after the opening.", True),
    _option(_B.OFFER_FOLDED, "Many items with longer texts, in large rows that open.", True),
    _option(_B.OFFER_INDEX, "Few items with short names, in very large rows edge to edge.", True),
    _option(_B.OFFER_BLOCKS, "Items as blocks of the client's strong colours, edge to edge.", True),
    _option(_B.OFFER_SHOWCASE, "Pieces to look at, as large coloured pictures.", True, 1, 8),
    _option(_B.STEPS_COLUMNS, "What happens first, next and last, as numbered columns.", True),
    _option(_B.STEPS_PATH, "The same, as a numbered path beside the introduction.", True),
    _option(_B.STEPS_NUMBERS, "Three or four steps under very large numbers.", True),
    _option(_B.ABOUT_PORTRAIT, "Who they are or why it matters, beside one picture.", False, 1, 1),
    _option(_B.ABOUT_STATEMENT, "One idea in large type. Give it a short text."),
    _option(_B.ABOUT_PEOPLE, "The team. Takes one portrait per person.", True, 1, 8),
    _option(_B.FACTS_ROW, "Figures the client gave, side by side. A title is a figure.", True),
    _option(_B.FACTS_BESIDE, "The same figures, one below the other beside the words.", True),
    _option(_B.PROOF_CARDS, "Customers' own words, side by side.", True),
    _option(_B.PROOF_SINGLE, "Customers' own words in large type, one below the other.", True),
    _option(_B.PROOF_PORTRAITS, "Customers' own words beside each one's portrait.", True, 1, 8),
    _option(_B.GALLERY_GRID, "Pictures of equal weight.", False, 2, 8),
    _option(_B.GALLERY_FEATURE, "One leading picture with others beside it.", False, 2, 4),
    _option(_B.GALLERY_STRIP, "Pictures in one row that moves sideways.", False, 3, 8),
    _option(_B.PRICING_CARDS, "Plans or prices to compare, as cards.", True),
    _option(_B.PRICING_LIST, "A longer price list, one line each.", True),
    _option(_B.QUESTIONS_FOLDED, "Questions that open one by one. For many or long answers.", True),
    _option(_B.QUESTIONS_OPEN, "Questions with every answer in view. For few, short ones.", True),
    _option(_B.CONTACT_BOLD, "The last invitation to act, on the main colour."),
    _option(_B.CONTACT_DETAILS, "Ways to reach the business: address, phone, hours.", True),
)


class LayoutSection(Contract):
    # The approved page plan's own id for the section. Its words come from the approved copy.
    section_id: Slug
    block: SectionBlock
    # What each picture should show. The client supplies the pictures themselves.
    pictures: list[ShortText] = Field(default_factory=list, max_length=8)
    # Each one left out keeps the block's own look, as in every layout stored before these existed.
    tone: Tone | None = None
    heading: HeadingSize | None = None
    align: Align | None = None
    columns: int | None = Field(default=None, ge=2, le=4)
    picture_side: PictureSide | None = None
    # A strip of the client's drawing below the section.
    band: bool = False
    reason: MediumText

    @model_validator(mode="after")
    def _different_pictures(self) -> Self:
        if len(self.pictures) != len(set(self.pictures)):
            raise ValueError("Describe each picture of a section differently")
        return self


class PageLayout(Contract):
    """Output of the UI designer. It chooses and arranges, and holds none of the page's words."""

    concept: MediumText
    # The business's name, shown in the header and the footer.
    brand: ShortText
    header: HeaderBlock
    sections: list[LayoutSection] = Field(min_length=1, max_length=14)
    footer: FooterBlock
    # Where the page's buttons take the visitor.
    action_section_id: Slug
    open_questions: list[MediumText] = Field(default_factory=list, max_length=10)

    @model_validator(mode="after")
    def _own_references(self) -> Self:
        ids = [section.section_id for section in self.sections]
        if len(ids) != len(set(ids)):
            raise ValueError("Each section can appear only once")
        if self.action_section_id not in ids:
            raise ValueError("Buttons must lead to a section of this page")
        return self
