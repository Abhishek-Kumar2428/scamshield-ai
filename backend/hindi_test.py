from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "tmp"
OUT.mkdir(exist_ok=True)

hindi_font = ImageFont.truetype(
    str(FONTS / "NotoSansDevanagari-Bold.ttf"), 64,
    layout_engine=ImageFont.Layout.RAQM,
)
english_font = ImageFont.truetype(str(FONTS / "NotoSans-Bold.ttf"), 64)

img = Image.new("RGB", (1080, 1350), "white")
draw = ImageDraw.Draw(img)
draw.text((60, 200), "OTP किसी को न बताएं", font=hindi_font, fill="black")
draw.text((60, 400), "क्या आपका खाता बंद होगा?", font=hindi_font, fill="black")
draw.text((60, 600), "Never share your OTP", font=english_font, fill="black")
draw.text((60, 800), "EnfoldAI", font=english_font, fill="black")

img.save(OUT / "hindi_test.png")
print("saved", OUT / "hindi_test.png")