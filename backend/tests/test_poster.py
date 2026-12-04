import pytest
from PIL import Image

from analyzer import ScamType, analyze_text
from generators.poster import SIZES, generate_poster, poster_fits, render_poster

SAMPLE = analyze_text("Your KYC is not updated. Account will be blocked. Click the link today.")


def test_sizes():
    assert SIZES["phone"] == (1080, 1350)
    assert SIZES["a4"] == (2480, 3508)


@pytest.mark.parametrize("language", ["en", "hi"])
def test_poster_files_and_dimensions(tmp_path, language):
    paths = generate_poster(SAMPLE, language, tmp_path)
    assert [p.name for p in paths] == ["poster_phone.png", "poster_a4.png"]
    for path, expected in zip(paths, [SIZES["phone"], SIZES["a4"]]):
        with Image.open(path) as img:
            assert img.size == expected and img.format == "PNG"
    assert (tmp_path / "poster_alt.txt").read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("scam_type", list(ScamType))
@pytest.mark.parametrize("language", ["en", "hi"])
def test_every_type_renders_on_phone(scam_type, language):
    analysis = analyze_text("x").model_copy(update={"scam_type": scam_type})
    assert render_poster(analysis, language, "phone").size == (1080, 1350)


def test_readable_in_grayscale():
    gray = render_poster(SAMPLE, "en", "phone").convert("L")
    lo, hi = gray.getextrema()
    assert lo < 60 and hi > 220  # dark ink and a light background both exist
    # Footer brand band and white text keep strong contrast in grayscale
    assert gray.getpixel((5, 1340)) < 80


@pytest.mark.parametrize("scam_type", list(ScamType))
@pytest.mark.parametrize("language", ["en", "hi"])
@pytest.mark.parametrize("size_name", ["phone", "a4"])
def test_content_never_overflows_footer(scam_type, language, size_name):
    analysis = analyze_text("x").model_copy(update={"scam_type": scam_type})
    assert poster_fits(analysis, language, size_name)
