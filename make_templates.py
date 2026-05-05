"""Generate 25x25 crochet pixel-art templates from JPGs in this folder.

Each output PNG has:
  * a 25x25 grid of solid-color cells (image quantized to ~6 colors)
  * black gridlines (thicker every 5 cells)
  * row/column numbers along the top and left edges
  * a numbered color legend below the grid for yarn matching

Tweak the constants at the top to change size, palette, or styling and re-run.
"""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# -- Tunable parameters ------------------------------------------------------
GRID = 25
PALETTE_SIZE = 6
CELL_PX = 32
MARGIN_TOP = 48
MARGIN_LEFT = 48
MARGIN_RIGHT = 24
MARGIN_BELOW_GRID = 24
LEGEND_SWATCH = 36
LEGEND_GAP = 12
LEGEND_ROWS_MAX = 2          # legend wraps after this many rows
LEGEND_COL_W = 150           # space per legend column (swatch + label)
MERGE_DISTANCE = 28          # RGB euclidean distance below which palette colors are merged
MAJOR_LINE_EVERY = 5
MINOR_LINE_W = 1
MAJOR_LINE_W = 3
LINE_COLOR = (0, 0, 0)
NUMBER_COLOR = (40, 40, 40)
BG_COLOR = (255, 255, 255)
PAD_COLOR = (255, 255, 255)  # color used to pad non-square images

INPUT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = INPUT_DIR / "normalized"
EXTS = {".jpg", ".jpeg", ".png"}

# ---------------------------------------------------------------------------


def _load_font(size: int) -> ImageFont.ImageFont:
    """Try a few common Windows fonts; fall back to PIL default."""
    for name in ("arial.ttf", "segoeui.ttf", "verdana.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def square_pad(img: Image.Image, color=PAD_COLOR) -> Image.Image:
    """Pad the shorter side so the image becomes square, keeping it centered."""
    w, h = img.size
    if w == h:
        return img
    side = max(w, h)
    bg = Image.new("RGB", (side, side), color)
    bg.paste(img, ((side - w) // 2, (side - h) // 2))
    return bg


def _color_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def _merge_close_colors(
    indices: list[int], palette: list[tuple[int, int, int]], threshold: float
) -> tuple[list[int], list[tuple[int, int, int]]]:
    """Greedily merge palette entries whose RGB distance is below ``threshold``.

    For every pair of nearby colors, the less-used one is remapped to the more-used one.
    Returns a new (indices, palette) pair where the palette is dense and ordered by usage.
    """
    counts = [0] * len(palette)
    for v in indices:
        counts[v] += 1

    # Order palette indices by descending usage so the more common color "wins" on merge.
    order = sorted(range(len(palette)), key=lambda i: -counts[i])
    remap = {i: i for i in range(len(palette))}
    kept: list[int] = []
    for i in order:
        merged = False
        for k in kept:
            if _color_distance(palette[i], palette[k]) < threshold:
                remap[i] = k
                merged = True
                break
        if not merged:
            kept.append(i)

    # Build dense palette in usage order.
    dense_order = kept
    old_to_new = {old: new for new, old in enumerate(dense_order)}
    new_palette = [palette[old] for old in dense_order]
    new_indices = [old_to_new[remap[v]] for v in indices]
    return new_indices, new_palette


def quantize_to_palette(img25: Image.Image, palette_size: int) -> tuple[Image.Image, list[tuple[int, int, int]]]:
    """Quantize a 25x25 RGB image to ``palette_size`` colors and merge near-identical entries.

    Returns the quantized image (mode "P") plus the list of palette colors in index order.
    """
    pal_img = img25.convert("RGB").quantize(
        colors=palette_size, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    raw_palette = pal_img.getpalette() or []
    pixel_indices = list(pal_img.getdata())
    used_indices = sorted(set(pixel_indices))
    palette = [
        (raw_palette[i * 3], raw_palette[i * 3 + 1], raw_palette[i * 3 + 2])
        for i in used_indices
    ]
    remap = {old: new for new, old in enumerate(used_indices)}
    dense = [remap[v] for v in pixel_indices]

    dense, palette = _merge_close_colors(dense, palette, MERGE_DISTANCE)

    out = Image.new("P", pal_img.size)
    out.putdata(dense)
    return out, palette


def render_template(src_path: Path, dst_path: Path) -> None:
    img = Image.open(src_path).convert("RGB")
    img = square_pad(img)
    small = img.resize((GRID, GRID), Image.LANCZOS)
    indexed, palette = quantize_to_palette(small, PALETTE_SIZE)

    # Layout
    grid_w = grid_h = GRID * CELL_PX
    legend_cols = (len(palette) + LEGEND_ROWS_MAX - 1) // LEGEND_ROWS_MAX
    legend_rows = min(LEGEND_ROWS_MAX, len(palette))
    legend_w = legend_cols * LEGEND_COL_W + 20
    legend_h = legend_rows * (LEGEND_SWATCH + LEGEND_GAP) + 10

    canvas_w = max(MARGIN_LEFT + grid_w + MARGIN_RIGHT, MARGIN_LEFT + legend_w + MARGIN_RIGHT)
    canvas_h = MARGIN_TOP + grid_h + MARGIN_BELOW_GRID + legend_h + 20

    canvas = Image.new("RGB", (canvas_w, canvas_h), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    # Cells
    pixels = list(indexed.getdata())
    for row in range(GRID):
        for col in range(GRID):
            idx = pixels[row * GRID + col]
            color = palette[idx]
            x0 = MARGIN_LEFT + col * CELL_PX
            y0 = MARGIN_TOP + row * CELL_PX
            draw.rectangle(
                [x0, y0, x0 + CELL_PX, y0 + CELL_PX], fill=color
            )

    # Gridlines (draw all minor first, then major on top)
    for i in range(GRID + 1):
        is_major = (i % MAJOR_LINE_EVERY == 0)
        w = MAJOR_LINE_W if is_major else MINOR_LINE_W
        x = MARGIN_LEFT + i * CELL_PX
        y = MARGIN_TOP + i * CELL_PX
        draw.line(
            [(x, MARGIN_TOP), (x, MARGIN_TOP + grid_h)], fill=LINE_COLOR, width=w
        )
        draw.line(
            [(MARGIN_LEFT, y), (MARGIN_LEFT + grid_w, y)], fill=LINE_COLOR, width=w
        )

    # Numbers
    num_font = _load_font(int(CELL_PX * 0.45))
    for i in range(GRID):
        label = str(i + 1)
        # Top numbers
        cx = MARGIN_LEFT + i * CELL_PX + CELL_PX // 2
        cy_top = MARGIN_TOP - 16
        bbox = draw.textbbox((0, 0), label, font=num_font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((cx - tw // 2, cy_top - th // 2), label, fill=NUMBER_COLOR, font=num_font)
        # Left numbers
        cy = MARGIN_TOP + i * CELL_PX + CELL_PX // 2
        cx_left = MARGIN_LEFT - 18
        draw.text((cx_left - tw // 2, cy - th // 2), label, fill=NUMBER_COLOR, font=num_font)

    # Legend
    legend_font = _load_font(18)
    legend_x0 = MARGIN_LEFT
    legend_y0 = MARGIN_TOP + grid_h + MARGIN_BELOW_GRID
    for i, color in enumerate(palette):
        col = i // legend_rows
        row = i % legend_rows
        x = legend_x0 + col * LEGEND_COL_W
        y = legend_y0 + row * (LEGEND_SWATCH + LEGEND_GAP)
        draw.rectangle([x, y, x + LEGEND_SWATCH, y + LEGEND_SWATCH], fill=color, outline=LINE_COLOR, width=1)
        hex_label = "#%02X%02X%02X" % color
        draw.text(
            (x + LEGEND_SWATCH + 8, y + LEGEND_SWATCH // 2 - 10),
            f"{i + 1}  {hex_label}",
            fill=NUMBER_COLOR,
            font=legend_font,
        )

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst_path, "PNG")


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    sources = sorted(p for p in INPUT_DIR.iterdir() if p.suffix.lower() in EXTS and p.is_file())
    if not sources:
        print(f"No source images found in {INPUT_DIR}")
        return
    for src in sources:
        dst = OUTPUT_DIR / f"{src.stem}_{GRID}x{GRID}.png"
        try:
            render_template(src, dst)
            print(f"OK  {src.name} -> {dst.name}")
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {src.name}: {exc}")


if __name__ == "__main__":
    main()
