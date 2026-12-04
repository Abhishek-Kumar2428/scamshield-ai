import io

import pytest
from PIL import Image

import image_service
from safety_service import InputError

needs_cv = pytest.mark.skipif(not image_service.CV_AVAILABLE, reason="OpenCV is not installed")


def png_bytes(img):
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def test_load_image_rejects_garbage():
    with pytest.raises(InputError):
        image_service.load_image(b"not an image")


def test_large_image_is_scaled_down():
    img = image_service.load_image(png_bytes(Image.new("RGB", (4000, 1000), "white")))
    assert max(img.size) <= image_service.MAX_SIDE


@needs_cv
def test_qr_code_is_blurred():
    import cv2
    import numpy as np

    qr = cv2.QRCodeEncoder.create().encode("hxxp://fake-bank[.]example")
    qr = cv2.resize(qr, (400, 400), interpolation=cv2.INTER_NEAREST)
    canvas = np.full((700, 700, 3), 255, dtype="uint8")
    canvas[150:550, 150:550] = cv2.cvtColor(qr, cv2.COLOR_GRAY2BGR) if qr.ndim == 2 else qr
    img = Image.fromarray(canvas[:, :, ::-1])
    assert cv2.QRCodeDetector().detectAndDecode(canvas)[0]  # readable before
    blurred, qr_count, _ = image_service.blur_qr_and_faces(img)
    assert qr_count == 1
    after = np.array(blurred)[:, :, ::-1].copy()
    assert not cv2.QRCodeDetector().detectAndDecode(after)[0]  # unreadable after


@needs_cv
def test_blank_image_blurs_nothing():
    _, qr_count, face_count = image_service.blur_qr_and_faces(Image.new("RGB", (300, 300), "white"))
    assert (qr_count, face_count) == (0, 0)


@needs_cv
def test_face_boxes_are_blurred(monkeypatch):
    import numpy as np

    class FakeCascade:
        def __init__(self, *_):
            pass

        def empty(self):
            return False

        def detectMultiScale(self, *_, **__):
            return np.array([[50, 50, 100, 100]])

    monkeypatch.setattr(image_service, "_face_cascade", lambda: FakeCascade())
    noisy = Image.fromarray(np.random.randint(0, 255, (300, 300, 3), dtype="uint8"))
    blurred, _, faces = image_service.blur_qr_and_faces(noisy)
    assert faces == 1
    inside = np.array(blurred)[60:140, 60:140].std()
    outside = np.array(blurred)[200:290, 200:290].std()
    assert inside < outside / 2


def test_without_opencv_nothing_is_blurred_but_nothing_breaks(monkeypatch):
    monkeypatch.setattr(image_service, "CV_AVAILABLE", False)
    img = Image.new("RGB", (50, 50), "white")
    assert image_service.blur_qr_and_faces(img) == (img, 0, 0)
