"""Run a deterministic geometry example with no model or network access."""

import json

from .tiles import tiles


def main() -> None:
    sheet = (2500, 1600)
    size, overlap = 1024, 128
    windows = tiles(*sheet, size, overlap)
    print(json.dumps({
        "stage": "geometry",
        "sheet_px": sheet,
        "tile_size": size,
        "minimum_overlap": overlap,
        "tile_count": len(windows),
        "windows": windows,
    }))


if __name__ == "__main__":
    main()
