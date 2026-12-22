"""Pixel windows use half-open bounds in the source image coordinate system."""


def _starts(length: int, size: int, stride: int) -> list[int]:
    last = max(0, length - size)
    starts = list(range(0, last, stride))
    return starts + [last]


def tiles(width: int, height: int, size: int, overlap: int) -> list[tuple[int, int, int, int]]:
    """Return row-major (left, top, right, bottom) tiles with at least the requested overlap."""
    if any(type(n) is not int for n in (width, height, size, overlap)):
        raise TypeError("Pixel dimensions must be integers")
    if min(width, height, size) <= 0 or not 0 <= overlap < size:
        raise ValueError("Positive dimensions and 0 <= overlap < size required")
    stride = size - overlap
    xs = _starts(width, size, stride)
    ys = _starts(height, size, stride)
    return [
        (x, y, min(x + size, width), min(y + size, height))
        for y in ys for x in xs
    ]
