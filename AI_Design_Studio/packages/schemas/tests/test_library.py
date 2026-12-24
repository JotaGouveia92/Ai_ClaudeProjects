"""The library's looks are complete, readable and only made of parts that exist."""

import pytest
from pydantic import ValidationError
from studio_schemas import DESIGN_LIBRARY, ComponentStyle, DesignLibrary, Intensity, StartingPoint

POINTS = DESIGN_LIBRARY.starting_points


@pytest.mark.parametrize("palette", DESIGN_LIBRARY.palettes, ids=lambda palette: palette.id)
def test_every_palette_is_readable_in_both_themes(palette: object) -> None:
    looks = DESIGN_LIBRARY.tokens(POINTS[0]).model_dump()
    values = {name: getattr(palette, name).model_dump() for name in ("light", "dark")}
    tokens = type(DESIGN_LIBRARY.tokens(POINTS[0])).model_validate(looks | values)
    assert tokens.contrast_problems() == []
    assert tokens.light.background != tokens.dark.background


def test_every_part_has_a_name_of_its_own() -> None:
    for parts in (DESIGN_LIBRARY.palettes, DESIGN_LIBRARY.fonts, POINTS):
        ids = [part.id for part in parts]
        assert len(ids) == len(set(ids))
    assert {style.id for style in DESIGN_LIBRARY.components} == set(ComponentStyle)


def test_both_intensities_have_a_choice() -> None:
    palettes = {palette.id: palette.intensity for palette in DESIGN_LIBRARY.palettes}
    for intensity in Intensity:
        assert sum(point.intensity is intensity for point in POINTS) >= 5
    for point in POINTS:
        assert palettes[point.palette] is point.intensity


def test_a_look_cannot_name_a_part_that_does_not_exist() -> None:
    broken: StartingPoint = POINTS[0].model_copy(update={"palette": "neon"})
    data = DESIGN_LIBRARY.model_dump() | {"starting_points": [broken.model_dump()]}
    with pytest.raises(ValidationError, match="does not have"):
        DesignLibrary.model_validate(data)
