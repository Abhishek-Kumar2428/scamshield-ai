import pytest
from PIL import Image

from analyzer import ScamType, analyze_text
from content_service import BRAND, SLIDES, build_caption, build_slides
from generators.carousel import generate_carousel

SAMPLE = analyze_text("Your KYC is not updated. Account will be blocked. Click the link today.")


@pytest.mark.parametrize("scam_type", list(ScamType))
@pytest.mark.parametrize("language", ["en", "hi"])
def test_slide_text_is_max_12_words_with_brand(scam_type, language):
    analysis = analyze_text("x").model_copy(update={"scam_type": scam_type})
    slides = build_slides(analysis, language)
    assert 5 <= len(slides) <= 8
    for slide in slides:
        assert len(slide["text"].split()) + 1 <= 12, slide["text"]  # +1 for EnfoldAI


def test_every_type_has_both_languages_with_4_slides():
    for scam_type in ScamType:
        assert len(SLIDES[scam_type]["en"]) == 4
        assert len(SLIDES[scam_type]["hi"]) == 4


def test_help_slide_has_official_help_only():
    for language in ("en", "hi"):
        last = build_slides(SAMPLE, language)[-1]["text"]
        assert "1930" in last and "cybercrime.gov.in" in last


def test_hindi_slides_use_devanagari():
    for slide in build_slides(SAMPLE, "hi")[:4]:
        assert any("ऀ" <= ch <= "ॿ" for ch in slide["text"])


def test_no_advice_to_share_secrets():
    for scam_type in ScamType:
        action = SLIDES[scam_type]["en"][3].lower()
        assert not action.startswith(("share ", "send ", "install ", "pay "))


def test_bad_language_rejected():
    with pytest.raises(ValueError):
        build_slides(SAMPLE, "fr")


def test_caption_has_brand():
    assert BRAND in build_caption(SAMPLE, "en")


@pytest.mark.parametrize("language", ["en", "hi"])
def test_carousel_files(tmp_path, language):
    paths = generate_carousel(SAMPLE, language, tmp_path / language)
    assert len(paths) == 5
    for path in paths:
        assert path.exists()
        with Image.open(path) as img:
            assert img.size == (1080, 1350)
            assert img.format == "PNG"
    alt = (tmp_path / language / "alt.txt").read_text(encoding="utf-8").splitlines()
    assert len(alt) == 5 and all(BRAND in line for line in alt)
