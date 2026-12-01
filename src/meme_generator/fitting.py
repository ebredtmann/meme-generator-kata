"""Caption fitting: font size, outline width and line breaks.

Each Caption text is fitted on its own: it starts at about 1/10 of the image height, wraps at word
boundaries to about 90 % of the image width and shrinks while the block is taller than about 1/4
of the image. Text is never cut; if it does not fit at the smallest size, fitting fails.
"""

from collections.abc import Callable
from dataclasses import dataclass

MIN_FONT_PX = 14
LINE_WIDTH_RATIO = 0.9
BLOCK_HEIGHT_RATIO = 0.25


def initial_font_size(image_height: int) -> int:
    return max(MIN_FONT_PX, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(MIN_FONT_PX, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


@dataclass(frozen=True)
class FittedText:
    size: int
    lines: list[str]


class CaptionTooLongError(Exception):
    """A Caption text does not fit on the image even at the smallest font size."""

    def __init__(self, field: str = "") -> None:
        super().__init__(field)
        self.field = field


# (text, font size) -> width in px, including the outline
type MeasureWidth = Callable[[str, int], float]
# (lines, font size) -> height of the whole block in px, including the outline
type MeasureHeight = Callable[[list[str], int], float]


def wrap(words: list[str], size: int, max_width: float, width: MeasureWidth) -> list[str] | None:
    """Break `words` greedily into lines no wider than `max_width`.

    Returns None if a single word is wider than a line: words are never split or cut.
    """
    lines: list[str] = []
    current = ""
    for word in words:
        if width(word, size) > max_width:
            return None
        candidate = f"{current} {word}" if current else word
        if current and width(candidate, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def fit_text(
    text: str,
    image_size: tuple[int, int],
    width: MeasureWidth,
    height: MeasureHeight,
) -> FittedText:
    """Largest font size at which `text` wraps into a block that fits on the image."""
    image_width, image_height = image_size
    max_width = image_width * LINE_WIDTH_RATIO
    max_height = image_height * BLOCK_HEIGHT_RATIO
    words = text.split()
    for size in range(initial_font_size(image_height), min_font_size(image_height) - 1, -1):
        lines = wrap(words, size, max_width, width)
        if lines is not None and height(lines, size) <= max_height:
            return FittedText(size, lines)
    raise CaptionTooLongError
