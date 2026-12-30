"""Generate the 1200x630 separated-projects 'trailer' still.

Dark void brutalism with the Qat-Aegis gate emblem. Explicitly states three
separate projects, not one platform. Pillow + system DejaVu fonts only.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/linkedin-trailer.png"
SCALE = 2
W, H = 1200 * SCALE, 630 * SCALE

VOID = "#080808"
GRID_FINE = "#161B21"
GRID_MAJOR = "#1E252D"
TICK = "#3C4652"
SILVER = "#E6EDF3"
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

    for cx, sx in ((24, 1), (1176, -1)):
        for cy, sy in ((24, 1), (606, -1)):
            line(draw, (cx, cy, cx + 22 * sx, cy), TICK)
            line(draw, (cx, cy, cx, cy + 22 * sy), TICK)

    # Subtle green keystone glow behind the emblem (trailer lighting, no gradients).
    cx, cy, r = 945, 250, 190
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gr = 90 * SCALE
    gdraw.ellipse(
        ((cx * SCALE - gr), (cy * SCALE - gr), (cx * SCALE + gr), (cy * SCALE + gr)),
        fill=(0, 255, 102, 38),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(55 * SCALE))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Left title card.
    text(draw, (76, 62), "STATUS NOTE // 2026-12-30", font(MONO, 18), AMBER)
    text(draw, (74, 112), "THREE PROJECTS.", font(BOLD, 54), SILVER)
    text(draw, (74, 180), "NOT ONE PLATFORM.", font(BOLD, 54), AMBER)

    # Right circular gate emblem.
    circle(draw, cx, cy, r, "#46515E", 3)
    circle(draw, cx, cy, r - 10, "#2C3540", 2)
    circle(draw, cx, cy, r - 28, "#3C4652", 2)
    circle(draw, cx, cy, r - 44, "#262E37", 1)
    for i in range(60):
        angle = math.radians(i * 6)
        inner = r - 19 if i % 5 == 0 else r - 13
        line(
            draw,
            (
                cx + inner * math.cos(angle),
                cy + inner * math.sin(angle),
                cx + (r - 8) * math.cos(angle),
                cy + (r - 8) * math.sin(angle),
            ),
            "#596674" if i % 5 == 0 else TICK,
            2 if i % 5 == 0 else 1,
        )

    def p(x: float, y: float) -> tuple[float, float]:
        return cx + (x - 32) * 4.2, cy + (y - 32) * 4.2

    w = 12
    roof = [p(17, 46), p(17, 28), p(32, 16), p(47, 28), p(47, 46)]
    draw.line([tuple(v * SCALE for v in pt) for pt in roof], fill=SILVER, width=w * SCALE, joint="curve")
    door = [p(25, 46), p(25, 31), p(39, 31), p(39, 46)]
    draw.line([tuple(v * SCALE for v in pt) for pt in door], fill=SILVER, width=w * SCALE, joint="curve")
    kx, ky = p(32, 38)
    kr = 3.0 * 4.2
    draw.ellipse(
        tuple(v * SCALE for v in (kx - kr, ky - kr, kx + kr, ky + kr)),
        fill=GREEN,
    )

    # Three strictly separated status rows.
    line(draw, (76, 428, 1124, 428), TICK, 1)
    rows = [
        ("01", "QAT LAB", "ALPHA · ZERO PERSISTENCE · ARABIC OCR UNVALIDATED"),
        ("02", "QAT-AEGIS", "LOCAL PROTOTYPE · GATE 0 FAIL · 96 TESTS"),
        ("03", "BERMUTH VECTOR", "PRIVATE R&D · NOT RELEASED"),
    ]
    for idx, (num, name, status) in enumerate(rows):
        y = 448 + idx * 42
        text(draw, (76, y), num, font(MONO, 16), GREEN if idx < 2 else DIM)
        text(draw, (124, y), name, font(MONO, 16), SILVER)
        text(draw, (350, y), status, font(MONO, 15), MUTED if idx < 2 else DIM)
        if idx < 2:
            line(draw, (76, y + 32, 1124, y + 32), GRID_MAJOR, 1)

    text(
        draw,
        (76, 585),
        "ONE OWNER · SEPARATE BUYERS · SEPARATE CUSTODY · 10 DISCOVERY CONVERSATIONS",
        font(MONO, 13),
        DIM,
    )
    return img.resize((1200, 630), Image.Resampling.LANCZOS)


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
