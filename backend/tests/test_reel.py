import io

from PIL import Image

from analyzer import analyze_text
from generators.reel import generate_reel


def test_reel_is_a_looping_gif_with_five_frames(tmp_path):
    analysis = analyze_text("Your KYC will be blocked today. Update at hxxp://fake[.]example and share OTP")
    for lang in ("en", "hi"):
        gif = generate_reel(analysis, lang, tmp_path / lang)
        with Image.open(gif) as img:
            assert img.format == "GIF"
            assert img.n_frames == 5
            assert img.info.get("loop") == 0
            assert img.size == (540, 675)
        assert gif.stat().st_size < 3 * 1024 * 1024
