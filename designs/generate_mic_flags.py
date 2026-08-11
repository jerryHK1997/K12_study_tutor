#!/usr/bin/env python3
"""Generate EdUHK-green microphone flag designs (print-ready)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
ART = Path("/opt/cursor/artifacts")
ART.mkdir(parents=True, exist_ok=True)

# EdUHK-inspired institutional greens (logo leaf family)
EDUHK_GREEN = (0, 107, 63)  # #006B3F
EDUHK_GREEN_DEEP = (0, 84, 50)  # #005432
EDUHK_GREEN_LIGHT = (0, 140, 82)  # #008C52
WHITE = (255, 255, 255)

SIZE = 2400
MARGIN = 200


def load_cjk_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size, index=0)
            except OSError:
                try:
                    return ImageFont.truetype(path, size=size)
                except OSError:
                    continue
    return ImageFont.load_default()


def load_latin_bold(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return load_cjk_font(size)


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_w: int,
    max_h: int,
    loader,
    start: int,
    min_size: int = 48,
) -> tuple[ImageFont.ImageFont, int, int]:
    size = start
    while size >= min_size:
        font = loader(size)
        tw, th = text_size(draw, text, font)
        if tw <= max_w and th <= max_h:
            return font, tw, th
        size -= 4
    font = loader(min_size)
    tw, th = text_size(draw, text, font)
    return font, tw, th


def vertical_gradient(size: int, c1: tuple[int, int, int], c2: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (size, size), c1)
    pixels = img.load()
    for y in range(size):
        t = y / (size - 1)
        color = (
            int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t),
        )
        for x in range(size):
            pixels[x, y] = color
    return img


def add_vignette(img: Image.Image, strength: float = 0.2) -> Image.Image:
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for i in range(90):
        alpha = int(strength * 255 * (i / 90) ** 2)
        pad = int(i * max(w, h) / 180)
        draw.rectangle(
            [pad, pad, w - 1 - pad, h - 1 - pad],
            outline=(0, 35, 22, alpha),
        )
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def frame_layer(size: int) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    inset = 96
    draw.rectangle(
        [inset, inset, size - 1 - inset, size - 1 - inset],
        outline=(255, 255, 255, 95),
        width=5,
    )
    draw.rectangle(
        [inset + 22, inset + 22, size - 1 - inset - 22, size - 1 - inset - 22],
        outline=(255, 255, 255, 55),
        width=2,
    )
    return layer


def five_leaves_mark(size: int, opacity: int = 60) -> Image.Image:
    """Original five-leaf decorative mark (leaf count echoes EdUHK, geometry is original)."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx, cy = size // 2, int(size * 0.17)
    leaf_len = 70
    leaf_w = 34
    for angle in (-52, -26, 0, 26, 52):
        rad = math.radians(angle - 90)
        tip_x = cx + math.cos(rad) * leaf_len
        tip_y = cy + math.sin(rad) * leaf_len
        perp = rad + math.pi / 2
        base_x, base_y = cx, cy + 10
        points = [
            (base_x + math.cos(perp) * 5, base_y + math.sin(perp) * 5),
            (
                (base_x + tip_x) / 2 + math.cos(perp) * leaf_w * 0.55,
                (base_y + tip_y) / 2 + math.sin(perp) * leaf_w * 0.55,
            ),
            (tip_x + math.cos(perp) * leaf_w * 0.12, tip_y + math.sin(perp) * leaf_w * 0.12),
            (tip_x, tip_y),
            (tip_x - math.cos(perp) * leaf_w * 0.12, tip_y - math.sin(perp) * leaf_w * 0.12),
            (
                (base_x + tip_x) / 2 - math.cos(perp) * leaf_w * 0.55,
                (base_y + tip_y) / 2 - math.sin(perp) * leaf_w * 0.55,
            ),
            (base_x - math.cos(perp) * 5, base_y - math.sin(perp) * 5),
        ]
        draw.polygon(points, fill=(255, 255, 255, opacity))
    r = 14
    draw.ellipse([cx - r, cy + 12 - r, cx + r, cy + 12 + r], fill=(255, 255, 255, opacity + 25))
    return layer


def draw_text_with_tracking(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[float, float],
    font: ImageFont.ImageFont,
    fill,
    tracking: int = 0,
) -> None:
    x, y = xy
    for index, char in enumerate(text):
        draw.text((x, y), char, font=font, fill=fill)
        x += text_size(draw, char, font)[0] + (tracking if index < len(text) - 1 else 0)


def tracked_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, tracking: int) -> int:
    if not text:
        return 0
    width = sum(text_size(draw, ch, font)[0] for ch in text)
    width += tracking * (len(text) - 1)
    return width


def make_style1() -> Image.Image:
    img = vertical_gradient(SIZE, EDUHK_GREEN_LIGHT, EDUHK_GREEN_DEEP)
    img = add_vignette(img, 0.22)
    base = img.convert("RGBA")
    base = Image.alpha_composite(base, frame_layer(SIZE))
    base = Image.alpha_composite(base, five_leaves_mark(SIZE, 72))
    draw = ImageDraw.Draw(base)

    line1 = "第三届"
    line2 = "教育神经科学大会"
    max_w = SIZE - 2 * MARGIN

    font1, _, h1 = fit_font(draw, line1, max_w, 300, load_cjk_font, start=280)
    font2, _, h2 = fit_font(draw, line2, max_w, 340, load_cjk_font, start=200)

    tracking1, tracking2 = 10, 6
    w1 = tracked_width(draw, line1, font1, tracking1)
    w2 = tracked_width(draw, line2, font2, tracking2)

    gap = 88
    total_h = h1 + gap + h2
    cx = SIZE / 2
    y = SIZE / 2 - total_h / 2 + 36

    draw_text_with_tracking(draw, line1, (cx - w1 / 2, y), font1, WHITE, tracking1)
    y_div = y + h1 + gap / 2
    div_w = int(max(w1, w2) * 0.26)
    draw.rectangle(
        [cx - div_w / 2, y_div - 2, cx + div_w / 2, y_div + 2],
        fill=(255, 255, 255, 185),
    )
    draw_text_with_tracking(draw, line2, (cx - w2 / 2, y + h1 + gap), font2, WHITE, tracking2)
    return base.convert("RGB")


def make_style2() -> Image.Image:
    img = vertical_gradient(SIZE, EDUHK_GREEN, EDUHK_GREEN_DEEP)
    img = add_vignette(img, 0.2)
    base = img.convert("RGBA")
    base = Image.alpha_composite(base, frame_layer(SIZE))
    base = Image.alpha_composite(base, five_leaves_mark(SIZE, 70))
    draw = ImageDraw.Draw(base)

    edn = "EdN"
    year = "2026"
    max_w = SIZE - 2 * MARGIN

    font_edn, we, he = fit_font(draw, edn, max_w, 520, load_latin_bold, start=440)
    font_year, wy, hy = fit_font(draw, year, int(max_w * 0.75), 280, load_latin_bold, start=230)

    gap = 70
    total = he + gap + hy
    y = SIZE / 2 - total / 2 + 48
    draw.text((SIZE / 2 - we / 2, y), edn, font=font_edn, fill=WHITE)

    y_div = y + he + gap / 2
    div_w = int(max(we, wy) * 0.24)
    draw.rectangle(
        [SIZE / 2 - div_w / 2, y_div - 3, SIZE / 2 + div_w / 2, y_div + 3],
        fill=(255, 255, 255, 210),
    )
    draw.text((SIZE / 2 - wy / 2, y + he + gap), year, font=font_year, fill=WHITE)
    return base.convert("RGB")


def svg_style1() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="80mm" viewBox="0 0 800 800">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#008C52"/>
      <stop offset="100%" stop-color="#005432"/>
    </linearGradient>
  </defs>
  <rect width="800" height="800" fill="url(#bg)"/>
  <rect x="36" y="36" width="728" height="728" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="2"/>
  <rect x="48" y="48" width="704" height="704" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1"/>
  <g transform="translate(400,145)" fill="#ffffff" fill-opacity="0.28">
    <ellipse cx="0" cy="-28" rx="10" ry="26"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(-28)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(28)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(-52)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(52)"/>
    <circle cx="0" cy="6" r="7" fill-opacity="0.4"/>
  </g>
  <text x="400" y="360" text-anchor="middle" font-family="WenQuanYi Micro Hei, Noto Sans CJK, Microsoft YaHei, sans-serif" font-size="88" fill="#ffffff" letter-spacing="6">第三届</text>
  <rect x="340" y="400" width="120" height="3" fill="#ffffff" fill-opacity="0.7"/>
  <text x="400" y="490" text-anchor="middle" font-family="WenQuanYi Micro Hei, Noto Sans CJK, Microsoft YaHei, sans-serif" font-size="72" fill="#ffffff" letter-spacing="4">教育神经科学大会</text>
</svg>
"""


def svg_style2() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="80mm" viewBox="0 0 800 800">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#006B3F"/>
      <stop offset="100%" stop-color="#005432"/>
    </linearGradient>
  </defs>
  <rect width="800" height="800" fill="url(#bg)"/>
  <rect x="36" y="36" width="728" height="728" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="2"/>
  <rect x="48" y="48" width="704" height="704" fill="none" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1"/>
  <g transform="translate(400,145)" fill="#ffffff" fill-opacity="0.18">
    <ellipse cx="0" cy="-28" rx="10" ry="26"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(-28)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(28)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(-52)"/>
    <ellipse cx="0" cy="-28" rx="10" ry="26" transform="rotate(52)"/>
    <circle cx="0" cy="6" r="7" fill-opacity="0.35"/>
  </g>
  <text x="400" y="400" text-anchor="middle" font-family="DejaVu Sans, Helvetica Neue, Arial, sans-serif" font-size="170" font-weight="700" fill="#ffffff">EdN</text>
  <rect x="355" y="440" width="90" height="3" fill="#ffffff" fill-opacity="0.8"/>
  <text x="400" y="540" text-anchor="middle" font-family="DejaVu Sans, Helvetica Neue, Arial, sans-serif" font-size="92" font-weight="700" fill="#ffffff" letter-spacing="8">2026</text>
</svg>
"""


def main() -> None:
    style1 = make_style1()
    style2 = make_style2()

    p1_png = OUT / "mic-flag-style1-第三届教育神经科学大会.png"
    p2_png = OUT / "mic-flag-style2-EdN-2026.png"
    style1.save(p1_png, "PNG", dpi=(300, 300))
    style2.save(p2_png, "PNG", dpi=(300, 300))

    style1.save(ART / "mic-flag-style1-edn-conference.png", "PNG", dpi=(300, 300))
    style2.save(ART / "mic-flag-style2-edn-2026.png", "PNG", dpi=(300, 300))

    p1_svg = OUT / "mic-flag-style1-第三届教育神经科学大会.svg"
    p2_svg = OUT / "mic-flag-style2-EdN-2026.svg"
    p1_svg.write_text(svg_style1(), encoding="utf-8")
    p2_svg.write_text(svg_style2(), encoding="utf-8")
    (ART / "mic-flag-style1-edn-conference.svg").write_text(svg_style1(), encoding="utf-8")
    (ART / "mic-flag-style2-edn-2026.svg").write_text(svg_style2(), encoding="utf-8")

    # Preview thumbnails for quick review
    style1.resize((800, 800), Image.Resampling.LANCZOS).save(ART / "mic-flag-style1-preview.png")
    style2.resize((800, 800), Image.Resampling.LANCZOS).save(ART / "mic-flag-style2-preview.png")

    print("Wrote:")
    for path in (p1_png, p2_png, p1_svg, p2_svg):
        print(" ", path)


if __name__ == "__main__":
    main()
