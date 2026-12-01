import pytest
from PIL import Image, ImageChops

from meme_generator.fitting import CaptionTooLongError
from meme_generator.rendering import fit, render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


LONG_150 = ("When the build is green on the first try and nobody believes it " * 3)[:150]


def changed_box(before: Image.Image, after: Image.Image) -> tuple[int, int, int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox


@pytest.mark.parametrize("field", ["top_text", "bottom_text"])
def test_150_characters_fit_on_400_px(field: str) -> None:
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    fitted = fit(LONG_150, source.size, field)
    assert len(fitted.lines) > 1
    assert " ".join(fitted.lines) == " ".join(LONG_150.upper().split())

    args = (LONG_150, None) if field == "top_text" else (None, LONG_150)
    left, top, right, bottom = changed_box(source, render_caption(source, *args))
    assert left >= 400 * 0.05 - 2 and right <= 400 * 0.95 + 2
    assert bottom - top <= 100 + 2
    assert 0 < top and bottom < 400


def test_top_and_bottom_are_fitted_independently() -> None:
    size = (400, 400)
    assert fit("hi", size, "top_text").size > fit(LONG_150, size, "bottom_text").size


def test_word_of_60_characters_is_not_cut() -> None:
    source = Image.new("RGB", (400, 400), "black")
    with pytest.raises(CaptionTooLongError) as error:
        render_caption(source, None, "x" * 60)
    assert error.value.field == "bottom_text"


def test_word_of_60_characters_fits_on_a_wide_image() -> None:
    fitted = fit("x" * 60, (800, 600), "top_text")
    assert fitted.lines == ["X" * 60]
