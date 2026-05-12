import hashlib
import re
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_BG_PALETTE = ["#6B7280", "#64748B", "#7C3AED", "#2563EB", "#0F766E", "#374151"]
AVATAR_SIZE = (256, 256)
AVATAR_TEXT_COLOR = "#F8FAFC"


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 11 and digits.startswith("8"):
        digits = f"7{digits[1:]}"
    if len(digits) == 11 and digits.startswith("7"):
        return f"+{digits}"
    return phone


def get_avatar_bg_color(email: str) -> str:
    digest = hashlib.md5(email.encode("utf-8")).hexdigest()
    return AVATAR_BG_PALETTE[int(digest[:2], 16) % len(AVATAR_BG_PALETTE)]


def generate_avatar_file(email: str, name: str, user_pk):
    letter = (name[:1] or email[:1] or "?").upper()
    image = Image.new("RGB", AVATAR_SIZE, get_avatar_bg_color(email))
    drawer = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    left, top, right, bottom = drawer.textbbox((0, 0), letter, font=font)
    width = right - left
    height = bottom - top
    drawer.text(
        ((AVATAR_SIZE[0] - width) / 2, (AVATAR_SIZE[1] - height) / 2 - 8),
        letter,
        fill=AVATAR_TEXT_COLOR,
        font=font,
    )
    stream = BytesIO()
    image.save(stream, format="PNG")
    stream.seek(0)
    return ContentFile(stream.read(), name=f"user_{user_pk or 'new'}_avatar.png")
