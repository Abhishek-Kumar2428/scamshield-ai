from pathlib import Path

from config import (
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_IMAGE_MIME_TYPES,
    MAX_IMAGE_BYTES,
    MAX_TEXT_CHARS,
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


class InputError(ValueError):
    """User input was rejected. The message is safe to show to the user."""


def validate_text(text: str) -> str:
    """Return the stripped text, or raise InputError if it is empty or too long."""
    if text is None or not text.strip():
        raise InputError("Please enter some text to analyze.")
    cleaned = text.strip()
    if len(cleaned) > MAX_TEXT_CHARS:
        raise InputError(
            f"Text is too long. The maximum is {MAX_TEXT_CHARS} characters."
        )
    return cleaned


def validate_image(filename: str, content_type: str, data: bytes) -> str:
    """Check an uploaded image. Returns a safe file name (no folders in it)."""
    # Path traversal: keep only the last part of the name, whatever the slashes
    safe_name = Path((filename or "").replace("\\", "/")).name
    extension = Path(safe_name).suffix.lower()

    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise InputError("Unsupported file type. Please upload a PNG, JPG or JPEG image.")
    if (content_type or "").lower() not in ALLOWED_IMAGE_MIME_TYPES:
        raise InputError("Unsupported image type. Please upload a PNG, JPG or JPEG image.")
    if len(data) == 0:
        raise InputError("The uploaded file is empty.")
    if len(data) > MAX_IMAGE_BYTES:
        raise InputError(
            f"The image is too large. The maximum is {MAX_IMAGE_BYTES // (1024 * 1024)} MB."
        )

    # The file content must really be what the extension says
    if extension == ".png" and not data.startswith(PNG_MAGIC):
        raise InputError("The file is not a valid PNG image.")
    if extension in {".jpg", ".jpeg"} and not data.startswith(JPEG_MAGIC):
        raise InputError("The file is not a valid JPEG image.")

    return safe_name
