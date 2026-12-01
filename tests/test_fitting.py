import pytest

from meme_generator.fitting import (
    CaptionTooLongError,
    fit_text,
    initial_font_size,
    min_font_size,
    wrap,
)


# A fake font: every character is `size / 2` px wide, every line `size` px high.
def width(text: str, size: int) -> float:
    return len(text) * size / 2


def height(lines: list[str], size: int) -> float:
    return len(lines) * size


def test_font_size_bounds() -> None:
    assert initial_font_size(400) == 40
    assert min_font_size(400) == 14
    assert min_font_size(900) == 30
    assert initial_font_size(100) == min_font_size(100) == 14


def test_wrap_breaks_at_word_boundaries() -> None:
    assert wrap(["aa", "bb", "cc"], 10, 20, width) == ["aa", "bb", "cc"]
    assert wrap(["aa", "bb", "cc"], 10, 30, width) == ["aa bb", "cc"]


def test_wrap_never_splits_a_word() -> None:
    assert wrap(["abcdefg"], 10, 30, width) is None


def test_short_text_keeps_start_size() -> None:
    fitted = fit_text("hello", (400, 400), width, height)
    assert fitted.size == 40
    assert fitted.lines == ["hello"]


def test_long_text_shrinks_until_block_fits() -> None:
    text = " ".join(["word"] * 30)
    fitted = fit_text(text, (400, 400), width, height)
    assert 14 <= fitted.size < 40
    assert all(width(line, fitted.size) <= 360 for line in fitted.lines)
    assert height(fitted.lines, fitted.size) <= 100
    assert " ".join(fitted.lines) == text


def test_text_too_long_even_at_min_size_fails() -> None:
    with pytest.raises(CaptionTooLongError):
        fit_text("x " * 500, (400, 400), width, height)


def test_word_wider_than_a_line_at_min_size_fails() -> None:
    with pytest.raises(CaptionTooLongError):
        fit_text("x" * 60, (400, 400), width, height)
