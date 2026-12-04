import json
from pathlib import Path

import pytest
from PIL import Image

from make_samples import CASES, build_all

INPUTS = Path(__file__).resolve().parents[2] / "inputs"


@pytest.fixture(scope="module")
def samples(tmp_path_factory):
    out = tmp_path_factory.mktemp("samples")
    build_all(INPUTS, out)
    return out


@pytest.mark.parametrize("case", CASES)
def test_case_has_all_outputs_and_files_open(samples, case):
    folder = samples / case
    assert (folder / "original_input.txt").read_text(encoding="utf-8").strip()
    assert (folder / "cleaned_input.txt").read_text(encoding="utf-8").strip()
    analysis = json.loads((folder / "analysis.json").read_text(encoding="utf-8"))
    assert analysis["scam_type"] and len(analysis["official_resources"]) == 3
    for language in ("en", "hi"):
        carousel = folder / f"carousel_{language}"
        assert len(list(carousel.glob("slide_*.png"))) == 5
        assert len((carousel / "alt.txt").read_text(encoding="utf-8").splitlines()) == 5
        poster = folder / f"poster_{language}"
        for name, size in (("poster_phone.png", (1080, 1350)), ("poster_a4.png", (2480, 3508))):
            with Image.open(poster / name) as img:
                assert img.size == size
        for png in carousel.glob("slide_*.png"):
            with Image.open(png) as img:
                img.verify()


@pytest.mark.parametrize("case", CASES)
def test_cleaned_input_has_no_raw_personal_data_or_live_links(samples, case):
    cleaned = (samples / case / "cleaned_input.txt").read_text(encoding="utf-8")
    for leaked in ("Rahul Sharma", "90000 12345", "kyc.help@bank-support.example", "fakeuser@examplebank"):
        assert leaked not in cleaned
    assert "http://" not in cleaned and "https://" not in cleaned


def test_screenshot_case_states_the_ocr_limitation(samples):
    folder = samples / "fake_kyc"
    assert (folder / "original_screenshot.png").exists()
    assert "NOT built" in (folder / "SCREENSHOT_NOTE.txt").read_text(encoding="utf-8")
