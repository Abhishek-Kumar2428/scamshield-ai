"""Short looping reel as an animated GIF, built from the carousel slides with Pillow.

This is a GIF, not an MP4: no video tools are needed, and it plays everywhere.
"""
from pathlib import Path

from PIL import Image

from analyzer import Analysis
from generators.carousel import generate_carousel

REEL_SIZE = (540, 675)  # half of the slide size keeps the file small
FRAME_MS = 2500


def generate_reel(analysis: Analysis, language: str, out_dir: Path) -> Path:
    """Write reel.gif (one frame per slide, looping). Returns its path."""
    out_dir = Path(out_dir)
    slide_paths = generate_carousel(analysis, language, out_dir)
    frames = []
    for path in slide_paths:
        with Image.open(path) as img:
            frames.append(img.convert("RGB").resize(REEL_SIZE, Image.LANCZOS))
    # One shared palette so colors stay the same on every frame
    paletted = [f.quantize(colors=64, method=Image.Quantize.MEDIANCUT) for f in frames]
    gif_path = out_dir / "reel.gif"
    paletted[0].save(
        gif_path,
        save_all=True,
        append_images=paletted[1:],
        duration=FRAME_MS,
        loop=0,
        optimize=False,
    )
    return gif_path
