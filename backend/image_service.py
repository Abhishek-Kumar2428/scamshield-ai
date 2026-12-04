"""Screenshot handling: blur QR codes and faces, then read the text (OCR).

OpenCV (blurring) and Tesseract (OCR) are optional extras. If either is missing the
rest of the app still works, and the screenshot endpoint says plainly what is missing.
Nothing is stored. The blurred copy is only returned to the person who uploaded it.
"""
import io
import os
import shutil
from dataclasses import dataclass
from typing import List, Tuple

from PIL import Image, UnidentifiedImageError

from safety_service import InputError

Image.MAX_IMAGE_PIXELS = 40_000_000  # refuse decompression bombs
MAX_SIDE = 2400  # large screenshots are scaled down before processing

try:  # optional extras
    import cv2
    import numpy as np

    CV_AVAILABLE = True
except Exception:  # pragma: no cover - depends on the install
    cv2 = None
    np = None
    CV_AVAILABLE = False

try:
    import pytesseract

    _PYTESSERACT = True
except Exception:  # pragma: no cover
    pytesseract = None
    _PYTESSERACT = False

WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class OcrNotAvailable(Exception):
    """Tesseract (or pytesseract) is not installed."""


@dataclass
class ScreenshotResult:
    image: Image.Image  # blurred copy
    text: str  # raw OCR text (not yet redacted)
    qr_blurred: int
    faces_blurred: int
    blur_available: bool


def load_image(data: bytes) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError):
        raise InputError("The image could not be read. Please upload a valid PNG or JPG.")
    img = img.convert("RGB")
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE))
    return img


def _blur_box(arr, x: int, y: int, w: int, h: int) -> None:
    pad = int(0.1 * max(w, h))
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(arr.shape[1], x + w + pad), min(arr.shape[0], y + h + pad)
    if x1 <= x0 or y1 <= y0:
        return
    region = arr[y0:y1, x0:x1]
    k = max(15, (max(x1 - x0, y1 - y0) // 3) | 1)  # odd kernel, strong blur
    arr[y0:y1, x0:x1] = cv2.GaussianBlur(region, (k, k), 0)


def _face_cascade():
    """The face detector that ships with OpenCV, or None if it is missing."""
    if not CV_AVAILABLE:
        return None
    try:
        path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(path)
        return None if cascade.empty() else cascade
    except Exception:
        return None


def blur_qr_and_faces(img: Image.Image) -> Tuple[Image.Image, int, int]:
    """Return (blurred copy, QR codes blurred, faces blurred). Needs OpenCV."""
    if not CV_AVAILABLE:
        return img, 0, 0
    arr = np.array(img)[:, :, ::-1].copy()  # RGB -> BGR
    qr_count = face_count = 0

    try:
        found, points = cv2.QRCodeDetector().detectMulti(arr)
        if found and points is not None:
            for quad in points:
                x, y, w, h = cv2.boundingRect(quad.astype("int32"))
                _blur_box(arr, x, y, w, h)
                qr_count += 1
    except Exception:  # a detector failure must never break the request
        pass

    try:
        cascade = _face_cascade()
        if cascade is None:
            return Image.fromarray(arr[:, :, ::-1]), qr_count, 0
        gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
        for (x, y, w, h) in cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(40, 40)):
            _blur_box(arr, int(x), int(y), int(w), int(h))
            face_count += 1
    except Exception:
        pass

    return Image.fromarray(arr[:, :, ::-1]), qr_count, face_count


def _tesseract_ready() -> bool:
    if not _PYTESSERACT:
        return False
    if shutil.which("tesseract"):
        return True
    if os.name == "nt" and os.path.exists(WINDOWS_TESSERACT):
        pytesseract.pytesseract.tesseract_cmd = WINDOWS_TESSERACT
        return True
    return False


def _languages() -> str:
    try:
        have = set(pytesseract.get_languages(config=""))
    except Exception:
        return "eng"
    wanted: List[str] = [l for l in ("eng", "hin") if l in have]
    return "+".join(wanted) or "eng"


def read_text(img: Image.Image) -> str:
    if not _tesseract_ready():
        raise OcrNotAvailable()
    try:
        return pytesseract.image_to_string(img, lang=_languages(), timeout=30)
    except Exception:
        raise InputError("The text in the screenshot could not be read. Please paste the text instead.")


def process_screenshot(data: bytes) -> ScreenshotResult:
    img = load_image(data)
    blurred, qr, faces = blur_qr_and_faces(img)
    text = read_text(blurred)
    return ScreenshotResult(blurred, text, qr, faces, CV_AVAILABLE and _face_cascade() is not None)
