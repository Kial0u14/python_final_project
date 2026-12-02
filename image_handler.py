"""
Course: Python Programming
File: image_handler.py
Made by: Fernando Arguello, Diedericks Gadea
Date Creation: 11/27/2026
Latest Update: 12/01/2026
Description: Image layer (Pillow): opens, resizes, watermarks and saves property photos.
"""

import os

from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")

SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png")
WATERMARK_PRESETS = ["INSPECTED", "FOR SALE", "SOLD", "UNDER CONTRACT"]


# ---------------------------------------------------------------------------
# Opening photos
# ---------------------------------------------------------------------------
def is_supported(path):
    """True for .jpg, .jpeg and .png files (upper or lower case)."""
    return os.path.splitext(path)[1].lower() in SUPPORTED_EXTENSIONS


def load_image(path):
    """Open a photo as an RGB image. Raises ValueError (bad format/file) or FileNotFoundError."""
    if not is_supported(path):
        raise ValueError(f"Unsupported image format: {os.path.basename(path)}\n"
                         f"Please choose a {', '.join(SUPPORTED_EXTENSIONS)} file.")
    try:
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img)  # phone photos come rotated, this fixes it
            return img.convert("RGB")           # a copy in memory, so the file can be closed
    except FileNotFoundError:
        raise FileNotFoundError(f"Image not found:\n{path}")
    except (UnidentifiedImageError, OSError):  # e.g. a text file renamed to .jpg
        raise ValueError(f"The file is damaged or is not a real image:\n{os.path.basename(path)}")


def load_property_image(filename, placeholder_size=(800, 500)):
    """Load a listing's photo from images/. Returns (image, found); a placeholder if it is missing."""
    try:
        return load_image(os.path.join(IMAGES_DIR, filename)), True
    except (ValueError, FileNotFoundError):
        return make_placeholder(placeholder_size), False


# ---------------------------------------------------------------------------
# Resizing (none of these stretch the photo)
# ---------------------------------------------------------------------------
def crop_to_fill(img, size):
    """Exactly `size`, cutting the edges if needed (the property cards use this)."""
    return ImageOps.fit(img, size)


def fit_within(img, max_size):
    """The whole photo shrunk to fit inside max_size (the details popup uses this)."""
    copy = img.copy()  # thumbnail() changes the image it is called on, so we use a copy
    copy.thumbnail(max_size)
    return copy


# ---------------------------------------------------------------------------
# Text on images: placeholder and watermark
# ---------------------------------------------------------------------------
def get_font(size):
    """A bold font from the computer, or Pillow's default one if none is found."""
    for name in ("arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def text_box(draw, text, font):
    """(left, top, width, height) of the text. We need left/top to center it exactly."""
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    return left, top, right - left, bottom - top


def make_placeholder(size):
    """Grey image that says 'No photo available' (used when a listing has no photo)."""
    picture = Image.new("RGB", size, "#4A4F57")
    draw = ImageDraw.Draw(picture)
    font = get_font(max(12, size[0] // 18))
    left, top, width, height = text_box(draw, "No photo available", font)
    draw.text(((size[0] - width) / 2 - left, (size[1] - height) / 2 - top),
              "No photo available", fill="#D0D4DA", font=font)
    return picture


def add_watermark(img, text, opacity=170):
    """Return a NEW image with the text on a dark banner near the bottom."""
    text = str(text).strip().upper()
    if not text:
        raise ValueError("Please enter the watermark text.")

    base = img.convert("RGBA")  # RGBA has a transparency channel, we need it for the banner
    width, height = base.size

    # Start with a big font and make it smaller until the text fits in 85% of the photo width.
    font_size = max(12, width // 9)
    while True:
        font = get_font(font_size)
        left, top, text_w, text_h = text_box(ImageDraw.Draw(base), text, font)
        if text_w <= width * 0.85 or font_size <= 12:
            break
        font_size -= 2

    # Draw on a separate transparent layer and merge it with the photo at the end.
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    banner_h = text_h * 2
    banner_top = height - banner_h - int(height * 0.06)
    draw.rectangle([(0, banner_top), (width, banner_top + banner_h)], fill=(0, 0, 0, opacity))
    draw.text(((width - text_w) / 2 - left, banner_top + (banner_h - text_h) / 2 - top),
              text, font=font, fill=(255, 255, 255, 235))

    return Image.alpha_composite(base, overlay).convert("RGB")


# ---------------------------------------------------------------------------
# Saving
# ---------------------------------------------------------------------------
def save_image(img, path):
    """Save the image as JPG or PNG. Raises ValueError if the extension or the saving fails."""
    if not is_supported(path):
        raise ValueError(f"Please save the image as {', '.join(SUPPORTED_EXTENSIONS)}.")
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        if path.lower().endswith(".png"):
            img.save(path, "PNG")
        else:
            img.convert("RGB").save(path, "JPEG", quality=92)  # JPEG has no transparency
    except OSError as error:
        raise ValueError(f"The image could not be saved:\n{error}")
    return path


def suggested_filename(original_name, watermark_text=""):
    """Default name for the save dialog: house2.jpg + 'FOR SALE' -> house2_for_sale.jpg"""
    stem = os.path.splitext(os.path.basename(original_name))[0] or "photo"
    suffix = "_" + "_".join(watermark_text.lower().split()) if watermark_text else "_edited"
    return f"{stem}{suffix}.jpg"
