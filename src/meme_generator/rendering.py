"""Rendering: draw the Caption on one frame."""

from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import (
    CaptionTooLongError,
    FittedText,
    fit_text,
    initial_font_size,
    stroke_width,
)

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"

# Only used for measuring; ImageDraw needs an image to measure multiline text.
_MEASURE = ImageDraw.Draw(Image.new("L", (1, 1)))


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def _block_box(lines: list[str], size: int) -> tuple[float, float, float, float]:
    """Bounding box of the block drawn at (0, 0) with anchor "ma"."""
    return _MEASURE.multiline_textbbox(
        (0, 0),
        "\n".join(lines),
        font=_font(size),
        anchor="ma",
        align="center",
        stroke_width=stroke_width(size),
    )


def _line_width(text: str, size: int) -> float:
    return _font(size).getlength(text) + 2 * stroke_width(size)


def _block_height(lines: list[str], size: int) -> float:
    _, top, _, bottom = _block_box(lines, size)
    return bottom - top


def fit(text: str, image_size: tuple[int, int], field: str) -> FittedText:
    """Fit one Caption text in capitals; raises CaptionTooLongError naming `field`."""
    try:
        return fit_text(text.upper(), image_size, _line_width, _block_height)
    except CaptionTooLongError:
        raise CaptionTooLongError(field) from None


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Raises CaptionTooLongError if a text does not fit; the frame is then left untouched.
    """
    meme = frame.copy()
    width, height = meme.size
    margin = max(4, height // 40)
    top = fit(top_text, meme.size, "top_text") if top_text else None
    bottom = fit(bottom_text, meme.size, "bottom_text") if bottom_text else None
    draw = ImageDraw.Draw(meme)

    def write(fitted: FittedText, y: float) -> None:
        draw.multiline_text(
            (width / 2, y),
            "\n".join(fitted.lines),
            anchor="ma",
            align="center",
            font=_font(fitted.size),
            fill=FILL,
            stroke_width=stroke_width(fitted.size),
            stroke_fill=OUTLINE,
        )

    if top:
        _, box_top, _, _ = _block_box(top.lines, top.size)
        write(top, margin - box_top)
    if bottom:
        _, _, _, box_bottom = _block_box(bottom.lines, bottom.size)
        write(bottom, height - margin - box_bottom)
    return meme
