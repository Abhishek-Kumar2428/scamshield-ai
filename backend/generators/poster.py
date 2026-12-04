"""Awareness poster: phone (1080x1350) and A4 at 300 DPI (2480x3508).

Built from the same Analysis and slide text as the carousel. Dark text on
white, thick outlines and labels, so it reads in black and white too.
"""
from pathlib import Path
from typing import Dict, List

from PIL import Image, ImageDraw

from analyzer import Analysis
from content_service import BRAND, build_slides
from generators.carousel import ACCENT, BG, INK, _draw_line, _font, _font_for, _wrap

SIZES = {"phone": (1080, 1350), "a4": (2480, 3508)}
LIGHT = "#E5E7EB"
LH = 1.3  # line height factor
MIN_K = 0.87  # body text never goes below 40 px at phone size (46 * 0.87)
LABELS = {
    "en": {"signs": "Warning signs", "do": "What to do", "help": "Get help"},
    "hi": {"signs": "चेतावनी संकेत", "do": "क्या करें", "help": "मदद पाएं"},
}


def _sections(analysis: Analysis, language: str) -> List[Dict]:
    s = build_slides(analysis, language)
    lab = LABELS[language]
    return [
        {"kind": "headline", "text": s[0]["text"]},
        {"kind": "icon"},
        {"kind": "plain", "text": s[1]["text"]},
        {"kind": "box", "label": lab["signs"], "text": s[2]["text"], "fill": BG},
        {"kind": "box", "label": lab["do"], "text": s[3]["text"], "fill": BG},
        {"kind": "box", "label": lab["help"], "text": s[4]["text"], "fill": LIGHT},
    ]


def _layout(draw, sections, width, height, k):
    """Measure every section at size factor k. Returns (items, bottom_y)."""
    sc = width / 1080
    margin, gap = int(56 * sc), int(22 * sc)
    inner = width - 2 * margin
    y, items = int(40 * sc), []
    for sec in sections:
        item = dict(sec)
        item["y"] = y
        if sec["kind"] == "headline":
            size, pad = int(76 * sc * k), int(32 * sc)
            lines = _wrap(draw, sec["text"], size, inner - 2 * pad)
            h = len(lines) * int(size * LH) + 2 * pad
            item.update(size=size, pad=pad, lines=lines, h=h)
        elif sec["kind"] == "icon":
            item["h"] = int(120 * sc)
        elif sec["kind"] == "plain":
            size = int(46 * sc * k)
            lines = _wrap(draw, sec["text"], size, inner)
            item.update(size=size, lines=lines, h=len(lines) * int(size * LH))
        else:
            size, lsize, pad = int(46 * sc * k), int(40 * sc), int(22 * sc)
            lines = _wrap(draw, sec["text"], size, inner - 2 * pad)
            h = pad + int(lsize * LH) + len(lines) * int(size * LH) + pad
            item.update(size=size, lsize=lsize, pad=pad, lines=lines, h=h)
        y += item["h"] + gap
        items.append(item)
    return items, y - gap


def _fit(draw, sections, width, height, footer_h):
    """Shrink text step by step until everything fits above the footer."""
    sc = width / 1080
    limit = height - footer_h - int(24 * sc)
    k = 1.0
    while True:
        items, bottom = _layout(draw, sections, width, height, k)
        if bottom <= limit or k <= MIN_K:
            return items, bottom, limit
        k = round(k - 0.01, 2)


def poster_fits(analysis: Analysis, language: str, size_name: str) -> bool:
    """True if all poster content fits above the footer at the smallest allowed text size."""
    width, height = SIZES[size_name]
    draw = ImageDraw.Draw(Image.new("RGB", (width, height)))
    _, bottom, limit = _fit(draw, _sections(analysis, language), width, height, int(90 * width / 1080))
    return bottom <= limit


def render_poster(analysis: Analysis, language: str, size_name: str) -> Image.Image:
    width, height = SIZES[size_name]
    sc = width / 1080
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    footer_h = int(90 * sc)
    margin = int(56 * sc)
    sections = _sections(analysis, language)

    items, bottom, limit = _fit(draw, sections, width, height, footer_h)
    # Spread leftover space evenly between sections
    spare = limit - bottom
    extra = max(0, spare) // max(1, len(items) - 1)
    for n, item in enumerate(items):
        item["y"] += extra * n

    for item in items:
        y, h = item["y"], item["h"]
        if item["kind"] == "headline":
            draw.rectangle([margin, y, width - margin, y + h], fill=ACCENT)
            ty = y + item["pad"]
            for words in item["lines"]:
                _draw_line(draw, words, margin + item["pad"], ty, item["size"], "#FFFFFF")
                ty += int(item["size"] * LH)
        elif item["kind"] == "icon":
            cx, top, r = width // 2, y, h
            half = int(r * 0.45)
            pts = [(cx - half, top), (cx + half, top), (cx + half, top + int(r * 0.55)),
                   (cx, top + r), (cx - half, top + int(r * 0.55))]
            draw.polygon(pts, outline=ACCENT, fill=BG, width=int(10 * sc))
            draw.line([(cx - half * 0.45, top + r * 0.45), (cx - half * 0.1, top + r * 0.62),
                       (cx + half * 0.5, top + r * 0.28)], fill=ACCENT, width=int(14 * sc))
        elif item["kind"] == "plain":
            ty = y
            for words in item["lines"]:
                _draw_line(draw, words, margin, ty, item["size"], INK)
                ty += int(item["size"] * LH)
        else:
            draw.rectangle([margin, y, width - margin, y + h], fill=item["fill"],
                           outline=INK, width=int(6 * sc))
            ty = y + item["pad"]
            draw.text((margin + item["pad"], ty + int(item["lsize"] * 1.05)), item["label"],
                      font=_font_for(item["label"], item["lsize"]), fill=ACCENT, anchor="ls")
            ty += int(item["lsize"] * LH)
            for words in item["lines"]:
                _draw_line(draw, words, margin + item["pad"], ty, item["size"], INK)
                ty += int(item["size"] * LH)

    draw.rectangle([0, height - footer_h, width, height], fill=ACCENT)
    brand_font = _font("NotoSans-Bold.ttf", int(60 * sc))
    draw.text((width // 2, height - footer_h // 2), BRAND, font=brand_font, fill="#FFFFFF", anchor="mm")
    return img


def generate_poster(analysis: Analysis, language: str, out_dir: Path) -> List[Path]:
    """Write poster_phone.png, poster_a4.png and poster_alt.txt."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slides = build_slides(analysis, language)
    paths = []
    for name in ("phone", "a4"):
        path = out_dir / f"poster_{name}.png"
        render_poster(analysis, language, name).save(path, dpi=(300, 300))
        paths.append(path)
    alt = (f"Awareness poster. Headline: {slides[0]['text']} "
           f"Explanation: {slides[1]['text']} Warning signs: {slides[2]['text']} "
           f"What to do: {slides[3]['text']} Help: {slides[4]['text'].replace(chr(10), ' ')} "
           f"Dark text on white with blue bars and a drawn shield icon. {BRAND} at the bottom.")
    (out_dir / "poster_alt.txt").write_text(alt + "\n", encoding="utf-8")
    return paths
