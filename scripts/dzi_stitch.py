#!/usr/bin/env python3
"""Reconstruct the full-resolution PNG from a DZI's max level — the exact inverse of
make_dzi.py's tiling. Used to recover a district's day image (for re-grading to a night
variant) when the pre-DZI `_graded.png` source isn't on disk.

    uv run python scripts/dzi_stitch.py viewer/central-hd.dzi /tmp/central-hd-day.png

Tiles overlap by `Overlap` px; adjacent tiles share identical pixels there, so pasting each
at its true origin (col*ts - overlap) reconstructs the source exactly (overwrites match).
"""
import re
import sys
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def stitch(dzi_path: Path, out: Path) -> None:
    xml = dzi_path.read_text()
    ts = int(re.search(r'TileSize="(\d+)"', xml).group(1))
    ov = int(re.search(r'Overlap="(\d+)"', xml).group(1))
    fmt = re.search(r'Format="(\w+)"', xml).group(1)
    w = int(re.search(r'Width="(\d+)"', xml).group(1))
    h = int(re.search(r'Height="(\d+)"', xml).group(1))
    files = dzi_path.parent / (dzi_path.stem + "_files")
    max_level = max(int(d.name) for d in files.iterdir() if d.name.isdigit())
    lvl = files / str(max_level)

    canvas = Image.new("RGB", (w, h))
    n = 0
    for tile in lvl.glob(f"*.{fmt}"):
        m = re.fullmatch(r"(\d+)_(\d+)", tile.stem)
        if not m:
            continue
        c, r = int(m.group(1)), int(m.group(2))
        x = c * ts - (ov if c > 0 else 0)
        y = r * ts - (ov if r > 0 else 0)
        canvas.paste(Image.open(tile).convert("RGB"), (x, y))
        n += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(f"stitched {dzi_path.name}: {n} tiles @ L{max_level} -> {out} ({w}x{h})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: dzi_stitch.py <in.dzi> <out.png>")
    stitch(Path(sys.argv[1]), Path(sys.argv[2]))
