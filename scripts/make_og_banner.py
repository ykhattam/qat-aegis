"""Generate the 1200x630 social preview banner (Qat Lab visual family).

No external assets or fonts: uses Pillow and system DejaVu fonts only.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/og-preview.png"
SCALE = 2
W, H = 1200 * SCALE, 630 * SCALE

VOID = "#0E1013"
GRID_FINE = "#171C22"
GRID_MAJOR = "#1E252D"
TICK = "#3C4652"
SILVER = "#DCE4EA"
MUTED = "#94A3B8"
AMBER = "#FFB800"
GREEN = "#00FF66"
DIM = "#64748B"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
MONO = FONT_DIR / "DejaVuSansMono.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size * SCALE)


def line(draw: ImageDraw.ImageDraw, xy: tuple[float, ...], fill: str, width: int = 1) -> None:
    draw.line(tuple(v * SCALE for v in xy), fill=fill, width=width * SCALE)


def text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    value: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
) -> None:
    draw.text((xy[0] * SCALE, xy[1] * SCALE), value, font=fnt, fill=fill)


def circle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    outline: str,
    width: int = 2,
) -> None:
    box = tuple(v * SCALE for v in (cx - r, cy - r, cx + r, cy + r))
    draw.ellipse(box, outline=outline, width=width * SCALE)


def build() -> Image.Image:
    img = Image.new("RGB", (W, H), VOID)
    draw = ImageDraw.Draw(img)

    for x in range(0, 1201, 30):
        line(draw, (x, 0, x, 630), GRID_MAJOR if x % 150 == 0 else GRID_FINE)
    for y in range(0, 631, 30):
        line(draw, (0, y, 1200, y), GRID_MAJOR if y % 150 == 0 else GRID_FINE)

    # Corner crop marks.
    for cx, sx in ((24, 1), (1176, -1)):
        for cy, sy in ((24, 1), (606, -1)):
            line(draw, (cx, cy, cx + 22 * sx, cy), TICK)
            line(draw, (cx, cy, cx, cy + 22 * sy), TICK)

    # Left typography.
    text(draw, (76, 196), "QAT-AEGIS //", font(BOLD, 72), SILVER)
    text(draw, (78, 296), "CUSTODIAN-GATED ACTION SUBSTRATE //", font(MONO, 23), MUTED)
    text(draw, (78, 340), "PERSONAL LAB MODE · GATE 0 FAIL", font(MONO, 21), AMBER)
    text(
        draw,
        (78, 550),
        "v1.0-personal · ed25519 · opa v1.23.0 · 96 tests · MIT",
        font(MONO, 14),
        DIM,
    )

    # Right circular gate emblem (matching docs/assets/logo.svg).
    cx, cy, r = 880, 315, 244
    circle(draw, cx, cy, r, "#46515E", 3)
    circle(draw, cx, cy, r - 10, "#2C3540", 2)
    circle(draw, cx, cy, r - 34, "#3C4652", 2)
    circle(draw, cx, cy, r - 52, "#262E37", 1)
    circle(draw, cx, cy, r - 118, "#1B2129", 1)

    for i in range(72):
        angle = math.radians(i * 5)
        inner = r - 24 if i % 6 == 0 else r - 17
        x1, y1 = cx + inner * math.cos(angle), cy + inner * math.sin(angle)
        x2, y2 = cx + (r - 11) * math.cos(angle), cy + (r - 11) * math.sin(angle)
        line(draw, (x1, y1, x2, y2), "#596674" if i % 6 == 0 else TICK, 2 if i % 6 == 0 else 1)

    # Gate mark scaled from the 64x64 logo into the emblem.
    def p(x: float, y: float) -> tuple[float, float]:
        return cx + (x - 32) * 5.2, cy + (y - 32) * 5.2

    w = 14
    roof = [p(17, 46), p(17, 28), p(32, 16), p(47, 28), p(47, 46)]
    draw.line([tuple(v * SCALE for v in pt) for pt in roof], fill=SILVER, width=w * SCALE, joint="curve")
    door = [p(25, 46), p(25, 31), p(39, 31), p(39, 46)]
    draw.line([tuple(v * SCALE for v in pt) for pt in door], fill=SILVER, width=w * SCALE, joint="curve")

    kx, ky = p(32, 38)
    kr = 3.2 * 5.2
    draw.ellipse(
        tuple(v * SCALE for v in (kx - kr, ky - kr, kx + kr, ky + kr)),
        fill=GREEN,
    )

    return img.resize((1200, 630), Image.Resampling.LANCZOS)


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
