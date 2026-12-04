"""Carousel PNGs (1080x1350) drawn with Pillow. Hindi is shaped with raqm."""
import re
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont

from analyzer import Analysis
from config import FONTS_DIR
from content_service import BRAND, build_slides

WIDTH, HEIGHT = 1080, 1350
BG = "#FFFFFF"
INK = "#111827"
ACCENT = "#1E3A8A"
MUTED = "#374151"
MARGIN = 90
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size, layout_engine=ImageFont.Layout.RAQM)


def _font_for(word: str, size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    base = "NotoSansDevanagari" if DEVANAGARI.search(word) else "NotoSans"
    return _font(f"{base}-{'Bold' if bold else 'Regular'}.ttf", size)


def _wrap(draw: ImageDraw.ImageDraw, text: str, size: int, max_width: int):
    """Wrap word by word, choosing the right font for each word."""
    lines = []
    for paragraph in text.split("\n"):
        current, current_w = [], 0
        space = draw.textlength(" ", font=_font("NotoSans-Bold.ttf", size))
        for word in paragraph.split():
            w = draw.textlength(word, font=_font_for(word, size))
            if current and current_w + space + w > max_width:
                lines.append(current)
                current, current_w = [], 0
            current_w += (space if current else 0) + w
            current.append(word)
        if current:
            lines.append(current)
    return lines


def _draw_line(draw, words, x, y, size, fill):
    space = draw.textlength(" ", font=_font("NotoSans-Bold.ttf", size))
    for word in words:
        font = _font_for(word, size)
        # Same baseline for Latin and Devanagari words
        draw.text((x, y + int(size * 1.05)), word, font=font, fill=fill, anchor="ls")
        x += draw.textlength(word, font=font) + space


def _fit_text(draw, text: str, max_width: int, max_height: int):
    for size in range(88, 47, -4):  # never below 48 px
        lines = _wrap(draw, text, size, max_width)
        line_h = int(size * 1.45)
        if len(lines) * line_h <= max_height:
            return size, lines, line_h
    return 48, _wrap(draw, text, 48, max_width), int(48 * 1.45)


def render_slide(label: str, text: str, number: int, total: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    # Top band with page counter
    draw.rectangle([0, 0, WIDTH, 140], fill=ACCENT)
    draw.text((MARGIN, 98), f"{number}/{total}", font=_font("NotoSans-Bold.ttf", 56),
              fill="#FFFFFF", anchor="ls")
    draw.text((WIDTH - MARGIN, 98), label, font=_font_for(label, 56), fill="#FFFFFF", anchor="rs")

    # Simple drawn shield icon (generic shape, no logos)
    cx, top = WIDTH // 2, 200
    shield = [(cx - 90, top), (cx + 90, top), (cx + 90, top + 110),
              (cx, top + 210), (cx - 90, top + 110)]
    draw.polygon(shield, outline=ACCENT, fill=BG, width=10)
    draw.line([(cx - 40, top + 90), (cx - 8, top + 125), (cx + 48, top + 55)], fill=ACCENT, width=14)

    # Main text, vertically centred in the middle area
    area_top, area_bottom = 470, 1150
    size, lines, line_h = _fit_text(draw, text, WIDTH - 2 * MARGIN, area_bottom - area_top)
    y = area_top + ((area_bottom - area_top) - len(lines) * line_h) // 2
    for words in lines:
        _draw_line(draw, words, MARGIN, y, size, INK)
        y += line_h

    # Footer brand
    draw.rectangle([0, HEIGHT - 130, WIDTH, HEIGHT], fill=ACCENT)
    brand_font = _font("NotoSans-Bold.ttf", 56)
    draw.text(((WIDTH - draw.textlength(BRAND, font=brand_font)) / 2, HEIGHT - 100), BRAND,
              font=brand_font, fill="#FFFFFF")
    return img


def generate_carousel(analysis: Analysis, language: str, out_dir: Path) -> List[Path]:
    """Write slide_1.png .. slide_5.png and alt.txt. Returns the PNG paths."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slides = build_slides(analysis, language)
    paths, alt_lines = [], []
    for i, slide in enumerate(slides, start=1):
        path = out_dir / f"slide_{i}.png"
        render_slide(slide["label"], slide["text"], i, len(slides)).save(path)
        paths.append(path)
        alt_lines.append(
            f"slide_{i}.png: Slide {i} of {len(slides)}, {slide['label']}. "
            f"Text: {slide['text'].replace(chr(10), ' ')} "
            f"White background, dark text, blue bars, drawn shield icon, {BRAND} at the bottom."
        )
    (out_dir / "alt.txt").write_text("\n".join(alt_lines) + "\n", encoding="utf-8")
    return paths
