import pytest

from config import MAX_IMAGE_BYTES, MAX_TEXT_CHARS
from safety_service import JPEG_MAGIC, PNG_MAGIC, InputError, validate_image, validate_text


def test_text_is_stripped():
    assert validate_text("  hello  ") == "hello"


@pytest.mark.parametrize("bad", ["", "   ", "\n\t "])
def test_empty_text_rejected(bad):
    with pytest.raises(InputError):
        validate_text(bad)


def test_very_long_text_rejected():
    with pytest.raises(InputError):
        validate_text("a" * (MAX_TEXT_CHARS + 1))


def test_text_at_limit_is_accepted():
    assert len(validate_text("a" * MAX_TEXT_CHARS)) == MAX_TEXT_CHARS


def test_valid_png_accepted():
    data = PNG_MAGIC + b"0" * 10
    assert validate_image("scam.png", "image/png", data) == "scam.png"


def test_valid_jpeg_accepted():
    data = JPEG_MAGIC + b"0" * 10
    assert validate_image("scam.JPG", "image/jpeg", data) == "scam.JPG"


def test_unsupported_extension_rejected():
    with pytest.raises(InputError):
        validate_image("scam.gif", "image/gif", b"GIF89a")


def test_unsupported_mime_rejected():
    with pytest.raises(InputError):
        validate_image("scam.png", "text/plain", PNG_MAGIC + b"0")


def test_oversized_image_rejected():
    data = PNG_MAGIC + b"0" * MAX_IMAGE_BYTES
    with pytest.raises(InputError):
        validate_image("scam.png", "image/png", data)


def test_empty_image_rejected():
    with pytest.raises(InputError):
        validate_image("scam.png", "image/png", b"")


def test_fake_png_rejected():
    with pytest.raises(InputError):
        validate_image("scam.png", "image/png", b"this is not an image")


def test_path_traversal_name_is_cleaned():
    data = PNG_MAGIC + b"0" * 10
    assert validate_image("../../evil.png", "image/png", data) == "evil.png"
    assert validate_image("..\\..\\evil.png", "image/png", data) == "evil.png"
