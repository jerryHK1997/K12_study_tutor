#!/usr/bin/env python3
"""Generate EdUHK-green microphone flag designs (print-ready).

- Single line; Traditional Chinese / English
- White background, EdUHK green handwriting type
- High ink occupancy, tight tracking
- 3 ZH + 3 EN variants
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
FONT_DIR = OUT / "fonts"
ART = Path("/opt/cursor/artifacts")
ART.mkdir(parents=True, exist_ok=True)

EDUHK_GREEN = (0, 107, 63)
EDUHK_GREEN_DEEP = (0, 84, 50)
EDUHK_GREEN_SOFT = (0, 125, 74)
WHITE = (255, 255, 255)

SIZE = 2400
MARGIN = 56  # very tight outer margin

ZH_TEXT = "第三屆教育神經科學大會"
EN_TEXT = "EdN 2026"

IANSUI = FONT_DIR / "Iansui-Regular.ttf"
CAVEAT = FONT_DIR / "Caveat-Bold.ttf"
PATRICK = FONT_DIR / "PatrickHand-Regular.ttf"
KALAM = FONT_DIR / "Kalam-Bold.ttf"


@dataclass
class Variant:
    key: str
    lang: str
    title: str
    text: str
    font: Path
    seed: int
    max_tilt: float
    y_jitter: float
    scale_jitter: float
    tracking_ratio: float  # fraction of font_size; negative tightens
    target_width: float  # 0-1 of usable width
    target_height: float  # 0-1 of usable height (cap)
    ink_weight: bool
    show_leaf: bool
    frame: str  # double | single | none
    underline: bool  # handwritten brush underline to add vertical mass
    word_gap_ratio: float  # space glyph width as fraction of font_size


VARIANTS: list[Variant] = [
    Variant(
        key="zh-v1",
        lang="zh",
        title="繁中 · 版本一（穩健緊湊）",
        text=ZH_TEXT,
        font=IANSUI,
        seed=11,
        max_tilt=2.0,
        y_jitter=2,
        scale_jitter=0.015,
        tracking_ratio=-0.16,
        target_width=0.985,
        target_height=0.50,
        ink_weight=True,
        show_leaf=False,
        frame="single",
        underline=False,
        word_gap_ratio=0.12,
    ),
    Variant(
        key="zh-v2",
        lang="zh",
        title="繁中 · 版本二（靈動+墨線）",
        text=ZH_TEXT,
        font=IANSUI,
        seed=22,
        max_tilt=6.0,
        y_jitter=7,
        scale_jitter=0.05,
        tracking_ratio=-0.14,
        target_width=0.98,
        target_height=0.50,
        ink_weight=True,
        show_leaf=False,
        frame="double",
        underline=True,
        word_gap_ratio=0.12,
    ),
    Variant(
        key="zh-v3",
        lang="zh",
        title="繁中 · 版本三（極致占幅）",
        text=ZH_TEXT,
        font=IANSUI,
        seed=33,
        max_tilt=3.2,
        y_jitter=4,
        scale_jitter=0.03,
        tracking_ratio=-0.18,
        target_width=0.99,
        target_height=0.52,
        ink_weight=True,
        show_leaf=False,
        frame="none",
        underline=True,
        word_gap_ratio=0.12,
    ),
    Variant(
        key="en-v1",
        lang="en",
        title="英文 · 版本一（Caveat 緊湊）",
        text=EN_TEXT,
        font=CAVEAT,
        seed=41,
        max_tilt=2.5,
        y_jitter=3,
        scale_jitter=0.02,
        tracking_ratio=-0.08,
        target_width=0.94,
        target_height=0.42,
        ink_weight=True,
        show_leaf=False,
        frame="single",
        underline=False,
        word_gap_ratio=0.12,
    ),
    Variant(
        key="en-v2",
        lang="en",
        title="英文 · 版本二（Patrick Hand）",
        text=EN_TEXT,
        font=PATRICK,
        seed=52,
        max_tilt=3.5,
        y_jitter=4,
        scale_jitter=0.03,
        tracking_ratio=-0.06,
        target_width=0.93,
        target_height=0.40,
        ink_weight=True,
        show_leaf=False,
        frame="double",
        underline=False,
        word_gap_ratio=0.12,
    ),
    Variant(
        key="en-v3",
        lang="en",
        title="英文 · 版本三（Kalam 飽滿）",
        text=EN_TEXT,
        font=KALAM,
        seed=63,
        max_tilt=2.2,
        y_jitter=2,
        scale_jitter=0.02,
        tracking_ratio=-0.07,
        target_width=0.95,
        target_height=0.44,
        ink_weight=True,
        show_leaf=False,
        frame="none",
        underline=False,
        word_gap_ratio=0.11,
    ),
]


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def crop_ink(im: Image.Image, pad: int = 2) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        return im
    l, t, r, b = bbox
    l = max(0, l - pad)
    t = max(0, t - pad)
    r = min(im.width, r + pad)
    b = min(im.height, b + pad)
    return im.crop((l, t, r, b))


def soft_frame(size: int, style: str) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if style == "none":
        return layer
    draw = ImageDraw.Draw(layer)
    inset = 40
    draw.rectangle(
        [inset, inset, size - 1 - inset, size - 1 - inset],
        outline=(*EDUHK_GREEN, 85),
        width=6,
    )
    if style == "double":
        draw.rectangle(
            [inset + 12, inset + 12, size - 1 - inset - 12, size - 1 - inset - 12],
            outline=(*EDUHK_GREEN, 48),
            width=2,
        )
    return layer


def five_leaves_mark(size: int, opacity: int = 40) -> Image.Image:
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx, cy = size // 2, int(size * 0.10)
    leaf_len, leaf_w = 36, 16
    for angle in (-52, -26, 0, 26, 52):
        rad = math.radians(angle - 90)
        tip_x = cx + math.cos(rad) * leaf_len
        tip_y = cy + math.sin(rad) * leaf_len
        perp = rad + math.pi / 2
        base_x, base_y = cx, cy + 5
        points = [
            (base_x + math.cos(perp) * 3, base_y + math.sin(perp) * 3),
            (
                (base_x + tip_x) / 2 + math.cos(perp) * leaf_w * 0.55,
                (base_y + tip_y) / 2 + math.sin(perp) * leaf_w * 0.55,
            ),
            (tip_x, tip_y),
            (
                (base_x + tip_x) / 2 - math.cos(perp) * leaf_w * 0.55,
                (base_y + tip_y) / 2 - math.sin(perp) * leaf_w * 0.55,
            ),
            (base_x - math.cos(perp) * 3, base_y - math.sin(perp) * 3),
        ]
        draw.polygon(points, fill=(*EDUHK_GREEN, opacity))
    r = 7
    draw.ellipse([cx - r, cy + 6 - r, cx + r, cy + 6 + r], fill=(*EDUHK_GREEN_SOFT, opacity + 12))
    return layer


def render_glyph(
    ch: str,
    font_path: Path,
    font_size: int,
    fill: tuple[int, int, int],
    *,
    tilt: float,
    scale: float,
    ink_weight: bool,
) -> Image.Image:
    gsize = max(12, int(font_size * scale))
    font = load_font(font_path, gsize)
    box = font.getbbox(ch)
    tw = max(1, box[2] - box[0])
    th = max(1, box[3] - box[1])
    pad = max(8, int(gsize * 0.2))

    shadow = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    ox, oy = -box[0] + pad, -box[1] + pad
    sd.text((ox + 2, oy + 3), ch, font=font, fill=(*EDUHK_GREEN_DEEP, 45))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=0.9))

    main = Image.new("RGBA", shadow.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(main)
    md.text((ox, oy), ch, font=font, fill=(*fill, 255))
    if ink_weight:
        md.text((ox + 0.7, oy + 0.2), ch, font=font, fill=(*fill, 255))

    canvas = Image.alpha_composite(shadow, main)
    if abs(tilt) > 0.05:
        canvas = canvas.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
    return crop_ink(canvas, pad=1)


def brush_underline(width: int, thickness: int, seed: int) -> Image.Image:
    """Irregular handwritten underline to add vertical visual weight."""
    rng = random.Random(seed + 99)
    h = thickness * 5
    layer = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    y_mid = h // 2
    points = []
    x = 0
    while x <= width:
        points.append((x, y_mid + rng.uniform(-thickness * 0.35, thickness * 0.35)))
        x += max(8, width // 28)
    # thick poly-stroke via repeated lines
    for offset in range(-thickness, thickness + 1):
        alpha = int(220 * (1 - abs(offset) / (thickness + 0.5)))
        shifted = [(px, py + offset * 0.15) for px, py in points]
        draw.line(shifted, fill=(*EDUHK_GREEN, alpha), width=2)
    return crop_ink(layer, pad=1)


def render_line(variant: Variant, font_size: int) -> Image.Image:
    rng = random.Random(variant.seed)
    tracking = int(font_size * variant.tracking_ratio)
    glyphs: list[Image.Image] = []

    for ch in variant.text:
        if ch == " ":
            gap = max(4, int(font_size * variant.word_gap_ratio))
            glyphs.append(Image.new("RGBA", (gap, 4), (0, 0, 0, 0)))
            continue
        tilt = rng.uniform(-variant.max_tilt, variant.max_tilt)
        if "\u4e00" <= ch <= "\u9fff":
            tilt *= 0.7
        scale = 1.0 + rng.uniform(-variant.scale_jitter, variant.scale_jitter)
        glyphs.append(
            render_glyph(
                ch,
                variant.font,
                font_size,
                EDUHK_GREEN,
                tilt=tilt,
                scale=scale,
                ink_weight=variant.ink_weight,
            )
        )

    if not glyphs:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))

    heights = [g.height for g in glyphs]
    widths = [g.width for g in glyphs]
    total_w = max(16, sum(widths) + tracking * (len(glyphs) - 1) + 4)
    total_h = max(heights) + int(variant.y_jitter * 3) + 8
    line = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))

    x = 2.0
    mid_y = total_h // 2
    for g in glyphs:
        dy = int(rng.uniform(-variant.y_jitter, variant.y_jitter))
        y = mid_y - g.height // 2 + dy
        paste_x = max(0, int(round(x)))
        paste_y = max(0, min(y, line.height - g.height))
        if paste_x + g.width > line.width:
            new = Image.new("RGBA", (paste_x + g.width + 2, line.height), (0, 0, 0, 0))
            new.alpha_composite(line, (0, 0))
            line = new
        line.alpha_composite(g, (paste_x, paste_y))
        x += g.width + tracking

    line = crop_ink(line, pad=2)

    if variant.underline:
        thickness = max(6, line.height // 14)
        under = brush_underline(line.width, thickness, variant.seed)
        gap = max(4, line.height // 18)
        stacked = Image.new(
            "RGBA",
            (max(line.width, under.width), line.height + gap + under.height),
            (0, 0, 0, 0),
        )
        stacked.alpha_composite(line, (0, 0))
        stacked.alpha_composite(under, ((stacked.width - under.width) // 2, line.height + gap))
        line = crop_ink(stacked, pad=2)

    return line


def fit_line_to_target(line: Image.Image, variant: Variant) -> Image.Image:
    usable = SIZE - 2 * MARGIN
    target_w = usable * variant.target_width
    target_h = usable * variant.target_height
    tw, th = line.size

    # For single-line CJK in a square, gently condense width / boost height
    # so the line claims more vertical presence without wrapping.
    if variant.lang == "zh":
        line = line.resize(
            (max(1, int(tw * 0.92)), max(1, int(th * 1.45))),
            Image.Resampling.LANCZOS,
        )
        tw, th = line.size
    elif variant.lang == "en":
        # Mild horizontal condense to tighten perceived Latin tracking
        line = line.resize(
            (max(1, int(tw * 0.90)), max(1, int(th * 1.08))),
            Image.Resampling.LANCZOS,
        )
        tw, th = line.size

    scale = min(target_w / tw, target_h / th)
    if variant.lang == "zh":
        # Prefer width fill for Chinese
        scale = target_w / tw
        if th * scale > target_h:
            scale = target_h / th

    new_size = (max(1, int(tw * scale)), max(1, int(th * scale)))
    return line.resize(new_size, Image.Resampling.LANCZOS)


def choose_font_size(variant: Variant) -> int:
    """Binary search a font size whose rendered ink roughly matches targets."""
    usable = SIZE - 2 * MARGIN
    target_w = usable * variant.target_width
    target_h = usable * variant.target_height
    # Cap EN size so tight tracking stays legible (not a mashed ink blob)
    lo, hi = 80, 720 if variant.lang == "en" else 520
    best = lo
    best_score = -1.0

    while lo <= hi:
        mid = (lo + hi) // 2
        line = render_line(variant, mid)
        tw, th = line.size
        if th > target_h * 1.08 or tw > target_w * 1.04:
            hi = mid - 1
            continue
        score = (tw / target_w) * 0.75 + (th / target_h) * 0.25
        if score > best_score:
            best_score = score
            best = mid
        lo = mid + 1
    return best


def compose_flag(text_layer: Image.Image, variant: Variant) -> Image.Image:
    base = Image.new("RGBA", (SIZE, SIZE), (*WHITE, 255))
    base = Image.alpha_composite(base, soft_frame(SIZE, variant.frame))
    if variant.show_leaf:
        base = Image.alpha_composite(base, five_leaves_mark(SIZE, 42))

    tw, th = text_layer.size
    x = (SIZE - tw) // 2
    y = (SIZE - th) // 2
    base.alpha_composite(text_layer, (x, y))
    return base.convert("RGB")


def make_variant(variant: Variant) -> Image.Image:
    if not variant.font.exists():
        raise SystemExit(f"Missing font: {variant.font}")
    size = choose_font_size(variant)
    line = render_line(variant, size)
    line = fit_line_to_target(line, variant)
    print(f"  {variant.key}: font={size}px ink={line.size}")
    return compose_flag(line, variant)


def svg_for(variant: Variant, font_family: str, font_size: int) -> str:
    leaf = ""
    if variant.show_leaf:
        leaf = """
  <g transform="translate(400,88)" fill="#006B3F" fill-opacity="0.2">
    <ellipse cx="0" cy="-16" rx="6" ry="14"/>
    <ellipse cx="0" cy="-16" rx="6" ry="14" transform="rotate(-28)"/>
    <ellipse cx="0" cy="-16" rx="6" ry="14" transform="rotate(28)"/>
    <ellipse cx="0" cy="-16" rx="6" ry="14" transform="rotate(-52)"/>
    <ellipse cx="0" cy="-16" rx="6" ry="14" transform="rotate(52)"/>
  </g>"""
    frame = ""
    if variant.frame != "none":
        frame = """
  <rect x="20" y="20" width="760" height="760" fill="none" stroke="#006B3F" stroke-opacity="0.32" stroke-width="3"/>"""
        if variant.frame == "double":
            frame += """
  <rect x="30" y="30" width="740" height="740" fill="none" stroke="#006B3F" stroke-opacity="0.16" stroke-width="1"/>"""
    spacing = -2 if variant.lang == "zh" else -6
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="80mm" viewBox="0 0 800 800">
  <rect width="800" height="800" fill="#ffffff"/>{frame}{leaf}
  <text x="400" y="445" text-anchor="middle" dominant-baseline="middle"
        font-family="{font_family}" font-size="{font_size}" fill="#006B3F"
        letter-spacing="{spacing}">{variant.text}</text>
</svg>
"""


def filename_for(variant: Variant, ext: str) -> str:
    if variant.lang == "zh":
        return f"mic-flag-zh-{variant.key[-2:]}-第三屆教育神經科學大會.{ext}"
    return f"mic-flag-en-{variant.key[-2:]}-EdN-2026.{ext}"


def build_contact_sheet(paths: list[Path]) -> Image.Image:
    thumbs = [Image.open(p).convert("RGB").resize((600, 600), Image.Resampling.LANCZOS) for p in paths]
    contact = Image.new("RGB", (600 * 3 + 40, 600 * 2 + 70), (245, 245, 245))
    labels = ["ZH-1", "ZH-2", "ZH-3", "EN-1", "EN-2", "EN-3"]
    draw = ImageDraw.Draw(contact)
    try:
        labelfont = load_font(IANSUI if IANSUI.exists() else CAVEAT, 28)
    except OSError:
        labelfont = ImageFont.load_default()
    for i, (thumb, label) in enumerate(zip(thumbs, labels)):
        r, c = divmod(i, 3)
        x, y = 10 + c * 610, 36 + r * 630
        contact.paste(thumb, (x, y))
        draw.text((x + 8, y - 28), label, fill=EDUHK_GREEN, font=labelfont)
    return contact


def main() -> None:
    index_rows: list[str] = []
    png_paths: list[Path] = []

    for variant in VARIANTS:
        print("Building", variant.key, variant.title)
        img = make_variant(variant)
        png_name = filename_for(variant, "png")
        svg_name = filename_for(variant, "svg")
        png_path = OUT / png_name
        svg_path = OUT / svg_name
        img.save(png_path, "PNG", dpi=(300, 300))
        png_paths.append(png_path)

        family = "Iansui, KaiTi, serif" if variant.lang == "zh" else f"{variant.font.stem}, Caveat, cursive"
        fsize = 86 if variant.lang == "zh" else 150
        svg_path.write_text(svg_for(variant, family, fsize), encoding="utf-8")

        preview = img.resize((800, 800), Image.Resampling.LANCZOS)
        img.save(ART / f"mic-flag-{variant.key}.png", "PNG", dpi=(300, 300))
        preview.save(ART / f"mic-flag-{variant.key}-preview.png", "PNG")

        index_rows.append(f"| {variant.title} | `{png_name}` | `{svg_name}` |")
        print("Wrote", png_path)

    contact = build_contact_sheet(png_paths)
    contact_path = OUT / "mic-flag-six-variants-sheet.png"
    contact.save(contact_path)
    contact.save(ART / "mic-flag-six-variants-sheet.png")

    readme = f"""# 麥克風標設計（六版本）

白底、教大綠字（`#006B3F`）、單行、手寫藝術字。繁體中文與英文各三版。

本輪重點：**字面占比提高、字距收緊**（英文尤甚）。

## 繁體中文 ·「第三屆教育神經科學大會」

| 版本 | PNG | SVG |
|------|-----|-----|
{chr(10).join(index_rows[:3])}

## English ·「EdN 2026」

| 版本 | PNG | SVG |
|------|-----|-----|
{chr(10).join(index_rows[3:])}

## 總覽

見 `mic-flag-six-variants-sheet.png`

## 再生

```bash
python3 designs/generate_mic_flags.py
```
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    print("Contact sheet:", contact_path)


if __name__ == "__main__":
    main()
