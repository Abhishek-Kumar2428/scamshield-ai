"""Build the samples/ folder from the synthetic files in inputs/.

Run from the backend folder:   python make_samples.py
Each case gets: original input, cleaned input, analysis JSON, carousel PNGs
with alt.txt (English and Hindi), and poster PNGs (phone and A4).
Nothing here calls the internet. Output is the same every time.
"""
import json
import shutil
import sys
from pathlib import Path

from analyzer import analyze_text
from config import ROOT_DIR
from generators.carousel import generate_carousel
from generators.poster import generate_poster
from preprocessing import preprocess

CASES = ["courier_scam", "fake_kyc", "fake_job_offer"]
SCREENSHOT_NOTE = (
    "The screenshot fake_kyc_screenshot.png shows the same text as the original input.\n"
    "Reading text from screenshots (OCR) is NOT built into this version, so the\n"
    "analysis was run on the text version, not on the image.\n"
)


def build_case(name: str, inputs_dir: Path, out_root: Path) -> Path:
    out = out_root / name
    out.mkdir(parents=True, exist_ok=True)
    original = (inputs_dir / f"{name}.txt").read_text(encoding="utf-8")
    cleaned = preprocess(original.strip())
    analysis = analyze_text(cleaned)

    (out / "original_input.txt").write_text(original, encoding="utf-8")
    (out / "cleaned_input.txt").write_text(cleaned + "\n", encoding="utf-8")
    (out / "analysis.json").write_text(
        json.dumps(analysis.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    for language in ("en", "hi"):
        generate_carousel(analysis, language, out / f"carousel_{language}")
        generate_poster(analysis, language, out / f"poster_{language}")

    screenshot = inputs_dir / f"{name}_screenshot.png"
    if screenshot.exists():
        shutil.copy(screenshot, out / "original_screenshot.png")
        (out / "SCREENSHOT_NOTE.txt").write_text(SCREENSHOT_NOTE, encoding="utf-8")
    return out


def build_all(inputs_dir: Path, out_root: Path) -> None:
    for name in CASES:
        build_case(name, inputs_dir, out_root)


if __name__ == "__main__":
    out_root = ROOT_DIR / "samples"
    build_all(ROOT_DIR / "inputs", out_root)
    print("Samples written to", out_root)
    sys.exit(0)
