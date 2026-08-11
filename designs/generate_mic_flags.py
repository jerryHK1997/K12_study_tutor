#!/usr/bin/env python3
"""Generate EdUHK-green microphone flag designs (print-ready)."""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
FONT_DIR = OUT / "fonts"
ART = Path("/opt/cursor/artifacts")
ART.mkdir(parents=True, exist_ok=True)

# EdUHK-inspired institutional greens
EDUHK_GREEN = (0, 107, 63)  # #006B3F
EDUHK_GREEN_DEEP = (0, 84, 50)  # #005432
EDUHK_GREEN_SOFT = (0, 125, 74)  # #007D4A
WHITE = (255, 255, 255)

SIZE = 2400
MARGIN = 160

# Traditional Chinese (single line)
STYLE1_TEXT = "第三屆教育神經科學大會"
STYLE2_TEXT = "EdN 2026"

CAVEAT = FONT_DIR / "Caveat-Bold.ttf"
IANSUI = FONT_DIR / "Iansui-Regular.ttf"  # 芫荽：繁體手寫風格
LXGW = FONT_DIR / "lxgw-wenkai-v1.501" / "LXGWWenKai-Medium.ttf"  # fallback


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def fit_font_size(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: Path,
    max_w: int,
    max_h: int,
    start: int,
    min_size: int = 48,
) -> tuple[ImageFont.ImageFont, int, int, int]:
    size = start
    while size >= min_size:
        font = load_font(font_path, size)
        tw, th = text_size(draw, text, font)
        # leave room for artistic jitter / rotation
        if tw <= max_w * 0.92 and th <= max_h * 0.85:
            return font, tw, th, size
        size -= 4
    font = load_font(font_path, min_size)
    tw, th = text_size(draw, text, font)
    return font, tw, th, min_size


def soft_frame(size: int) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    inset = 90
    draw.rectangle(
        [inset, inset, size - 1 - inset, size - 1 - inset],
        outline=(*EDUHK_GREEN, 70),
        width=4,
    )
    draw.rectangle(
        [inset + 18, inset + 18, size - 1 - inset - 18, size - 1 - inset - 18],
        outline=(*EDUHK_GREEN, 40),
        width=2,
    )
    return layer


def five_leaves_mark(size: int, opacity: int = 55) -> Image.Image:
    """Original five-leaf decorative mark (echoes EdUHK leaf count)."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx, cy = size // 2, int(size * 0.16)
    leaf_len = 58
    leaf_w = 28
    for angle in (-52, -26, 0, 26, 52):
        rad = math.radians(angle - 90)
        tip_x = cx + math.cos(rad) * leaf_len
        tip_y = cy + math.sin(rad) * leaf_len
        perp = rad + math.pi / 2
        base_x, base_y = cx, cy + 8
        points = [
            (base_x + math.cos(perp) * 4, base_y + math.sin(perp) * 4),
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
            (base_x - math.cos(perp) * 4, base_y - math.sin(perp) * 4),
        ]
        draw.polygon(points, fill=(*EDUHK_GREEN, opacity))
    r = 11
    draw.ellipse(
        [cx - r, cy + 10 - r, cx + r, cy + 10 + r],
        fill=(*EDUHK_GREEN_SOFT, opacity + 20),
    )
    return layer


def render_handwritten_line(
    text: str,
    font_path: Path,
    font_size: int,
    fill: tuple[int, int, int],
    seed: int = 7,
    max_tilt: float = 5.5,
    y_jitter: float = 10.0,
    scale_jitter: float = 0.06,
    tracking: int = 8,
) -> Image.Image:
    """Render one line with handwriting-like per-glyph variation and soft ink shadow."""
    rng = random.Random(seed)
    probe = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    probe_draw = ImageDraw.Draw(probe)

    glyphs: list[Image.Image] = []
    for ch in text:
        if ch == " ":
            space_w = max(int(font_size * 0.32), 14)
            glyphs.append(Image.new("RGBA", (space_w, 4), (0, 0, 0, 0)))
            continue

        scale = 1.0 + rng.uniform(-scale_jitter, scale_jitter)
        gsize = max(12, int(font_size * scale))
        font = load_font(font_path, gsize)
        tw, th = text_size(probe_draw, ch, font)
        pad = int(gsize * 0.55)
        # shadow layer (blurred), then crisp main stroke on top — keeps color solid
        shadow_layer = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        sd.text((pad + 4, pad + 5), ch, font=font, fill=(*EDUHK_GREEN_DEEP, 56))
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=1.6))

        main_layer = Image.new("RGBA", shadow_layer.size, (0, 0, 0, 0))
        md = ImageDraw.Draw(main_layer)
        md.text((pad, pad), ch, font=font, fill=(*fill, 255))
        # light second stroke for brush weight, same solid green
        md.text((pad + 0.6, pad + 0.4), ch, font=font, fill=(*fill, 255))

        canvas = Image.alpha_composite(shadow_layer, main_layer)

        angle = rng.uniform(-max_tilt, max_tilt)
        if "\u4e00" <= ch <= "\u9fff":
            angle *= 0.7
        rotated = canvas.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        glyphs.append(rotated)

    heights = [g.height for g in glyphs] or [1]
    total_w = sum(g.width for g in glyphs) + tracking * max(len(glyphs) - 1, 0) + 40
    total_h = max(heights) + int(y_jitter * 4) + 40
    line = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))

    x = 20
    mid_y = total_h // 2
    for g in glyphs:
        dy = int(rng.uniform(-y_jitter, y_jitter))
        y = mid_y - g.height // 2 + dy
        line.alpha_composite(g, (x, max(0, y)))
        x += g.width + tracking
    return line


def compose_flag(text_layer: Image.Image) -> Image.Image:
    base = Image.new("RGBA", (SIZE, SIZE), (*WHITE, 255))
    # very subtle paper texture via soft green wash at corners
    wash = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    for i in range(60):
        a = int(10 * (i / 60) ** 2)
        pad = int(i * SIZE / 140)
        wd.rectangle([pad, pad, SIZE - 1 - pad, SIZE - 1 - pad], outline=(*EDUHK_GREEN, a))
    base = Image.alpha_composite(base, wash)
    base = Image.alpha_composite(base, soft_frame(SIZE))
    base = Image.alpha_composite(base, five_leaves_mark(SIZE, 50))

    # fit text layer into center
    max_w = SIZE - 2 * MARGIN
    max_h = int(SIZE * 0.42)
    tw, th = text_layer.size
    scale = min(max_w / tw, max_h / th, 1.0)
    if scale < 1.0:
        text_layer = text_layer.resize(
            (max(1, int(tw * scale)), max(1, int(th * scale))),
            Image.Resampling.LANCZOS,
        )
        tw, th = text_layer.size

    x = (SIZE - tw) // 2
    y = (SIZE - th) // 2 + 28
    base.alpha_composite(text_layer, (x, y))
    return base.convert("RGB")


def make_style1() -> Image.Image:
    probe = Image.new("RGB", (SIZE, SIZE), WHITE)
    draw = ImageDraw.Draw(probe)
    if IANSUI.exists():
        font_path = IANSUI
    elif LXGW.exists():
        font_path = LXGW
    else:
        raise SystemExit("Missing Traditional Chinese handwriting font (Iansui / LXGW)")
    _, _, _, size = fit_font_size(
        draw, STYLE1_TEXT, font_path, SIZE - 2 * MARGIN, int(SIZE * 0.4), start=195
    )
    text_layer = render_handwritten_line(
        STYLE1_TEXT,
        font_path,
        size,
        EDUHK_GREEN,
        seed=2026,
        max_tilt=7.5,
        y_jitter=14,
        scale_jitter=0.09,
        tracking=0,
    )
    return compose_flag(text_layer)


def make_style2() -> Image.Image:
    probe = Image.new("RGB", (SIZE, SIZE), WHITE)
    draw = ImageDraw.Draw(probe)
    font_path = CAVEAT if CAVEAT.exists() else (IANSUI if IANSUI.exists() else LXGW)
    _, _, _, size = fit_font_size(
        draw, STYLE2_TEXT, font_path, SIZE - 2 * MARGIN, int(SIZE * 0.42), start=380
    )
    text_layer = render_handwritten_line(
        STYLE2_TEXT,
        font_path,
        size,
        EDUHK_GREEN,
        seed=26,
        max_tilt=8.0,
        y_jitter=12,
        scale_jitter=0.06,
        tracking=2,
    )
    return compose_flag(text_layer)


def svg_style1() -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="80mm" viewBox="0 0 800 800">
  <rect width="800" height="800" fill="#ffffff"/>
  <rect x="36" y="36" width="728" height="728" fill="none" stroke="#006B3F" stroke-opacity="0.28" stroke-width="2"/>
  <rect x="48" y="48" width="704" height="704" fill="none" stroke="#006B3F" stroke-opacity="0.16" stroke-width="1"/>
  <g transform="translate(400,130)" fill="#006B3F" fill-opacity="0.22">
    <ellipse cx="0" cy="-24" rx="9" ry="22"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(-28)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(28)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(-52)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(52)"/>
    <circle cx="0" cy="6" r="6" fill-opacity="0.35"/>
  </g>
  <text x="400" y="430" text-anchor="middle"
        font-family="Iansui, LXGW WenKai, KaiTi, STKaiti, serif"
        font-size="64" fill="#006B3F">{STYLE1_TEXT}</text>
</svg>
"""


def svg_style2() -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="80mm" viewBox="0 0 800 800">
  <rect width="800" height="800" fill="#ffffff"/>
  <rect x="36" y="36" width="728" height="728" fill="none" stroke="#006B3F" stroke-opacity="0.28" stroke-width="2"/>
  <rect x="48" y="48" width="704" height="704" fill="none" stroke="#006B3F" stroke-opacity="0.16" stroke-width="1"/>
  <g transform="translate(400,130)" fill="#006B3F" fill-opacity="0.22">
    <ellipse cx="0" cy="-24" rx="9" ry="22"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(-28)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(28)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(-52)"/>
    <ellipse cx="0" cy="-24" rx="9" ry="22" transform="rotate(52)"/>
    <circle cx="0" cy="6" r="6" fill-opacity="0.35"/>
  </g>
  <text x="400" y="440" text-anchor="middle"
        font-family="Caveat, Ma Shan Zheng, cursive"
        font-size="118" fill="#006B3F">{STYLE2_TEXT}</text>
</svg>
"""


def main() -> None:
    if not IANSUI.exists() and not LXGW.exists():
        raise SystemExit("Missing TC handwriting font under designs/fonts/ (Iansui or LXGW)")

    style1 = make_style1()
    style2 = make_style2()

    p1_png = OUT / "mic-flag-style1-第三屆教育神經科學大會.png"
    p2_png = OUT / "mic-flag-style2-EdN-2026.png"
    # remove old simplified-Chinese filename if present
    old = OUT / "mic-flag-style1-第三届教育神经科学大会.png"
    old_svg = OUT / "mic-flag-style1-第三届教育神经科学大会.svg"
    if old.exists():
        old.unlink()
    if old_svg.exists():
        old_svg.unlink()

    style1.save(p1_png, "PNG", dpi=(300, 300))
    style2.save(p2_png, "PNG", dpi=(300, 300))
    style1.save(ART / "mic-flag-style1-edn-conference.png", "PNG", dpi=(300, 300))
    style2.save(ART / "mic-flag-style2-edn-2026.png", "PNG", dpi=(300, 300))

    p1_svg = OUT / "mic-flag-style1-第三屆教育神經科學大會.svg"
    p2_svg = OUT / "mic-flag-style2-EdN-2026.svg"
    p1_svg.write_text(svg_style1(), encoding="utf-8")
    p2_svg.write_text(svg_style2(), encoding="utf-8")
    (ART / "mic-flag-style1-edn-conference.svg").write_text(svg_style1(), encoding="utf-8")
    (ART / "mic-flag-style2-edn-2026.svg").write_text(svg_style2(), encoding="utf-8")

    style1.resize((800, 800), Image.Resampling.LANCZOS).save(ART / "mic-flag-style1-preview.png")
    style2.resize((800, 800), Image.Resampling.LANCZOS).save(ART / "mic-flag-style2-preview.png")

    print("Wrote:")
    for path in (p1_png, p2_png, p1_svg, p2_svg):
        print(" ", path)


if __name__ == "__main__":
    main()
