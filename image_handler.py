import os

from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")  # edited photos are suggested to be saved here

SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png")
WATERMARK_PRESETS = ["INSPECTED", "FOR SALE", "SOLD", "UNDER CONTRACT"]

PLACEHOLDER_COLOR = "#4A4F57"
PLACEHOLDER_TEXT_COLOR = "#D0D4DA"


# ---------------------------------------------------------------------------
# 1. Loading & validation
# ---------------------------------------------------------------------------
def is_supported(path):
    """True if the file extension is .jpg, .jpeg or .png (case does not matter)."""
    return os.path.splitext(path)[1].lower() in SUPPORTED_EXTENSIONS


def load_image(path):

    if not is_supported(path):
        raise ValueError(f"Unsupported image format: {os.path.basename(path)}\n"
                         f"Please choose a {', '.join(SUPPORTED_EXTENSIONS)} file.")
    try:
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img)  # phone photos: apply their rotation
            return img.convert("RGB")           # new image in memory, so the file can be closed
    except FileNotFoundError:
        raise FileNotFoundError(f"Image not found:\n{path}")
    except (UnidentifiedImageError, OSError):
        raise ValueError(f"The file is damaged or is not a real image:\n{os.path.basename(path)}")


def load_property_image(filename, placeholder_size=(800, 500)):

    try:
        return load_image(os.path.join(IMAGES_DIR, filename)), True
    except (ValueError, FileNotFoundError):
        return make_placeholder(placeholder_size), False


# ---------------------------------------------------------------------------
# 2. Resizing (never stretches the photo)
# ---------------------------------------------------------------------------
def crop_to_fill(img, size):
    return ImageOps.fit(img, size)


def fit_within(img, max_size):
    copy = img.copy()          # thumbnail() changes the image in place, so work on a copy
    copy.thumbnail(max_size)
    return copy


# ---------------------------------------------------------------------------
# 3. Placeholder
# ---------------------------------------------------------------------------
def make_placeholder(size):
    picture = Image.new("RGB", size, PLACEHOLDER_COLOR)
    draw = ImageDraw.Draw(picture)
    font = get_font(max(12, size[0] // 18))
    text = "No photo available"
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    x = (size[0] - (right - left)) / 2 - left
    y = (size[1] - (bottom - top)) / 2 - top
    draw.text((x, y), text, fill=PLACEHOLDER_TEXT_COLOR, font=font)
    return picture


# ---------------------------------------------------------------------------
# 4. Watermark
# ---------------------------------------------------------------------------
def get_font(size):
    for name in ("arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def add_watermark(img, text, opacity=170):

    text = str(text).strip().upper()
    if not text:
        raise ValueError("Please enter the watermark text.")

    base = img.convert("RGBA")
    width, height = base.size

    # Start big and shrink the font until the text fits in 85% of the photo width
    font_size = max(12, width // 9)
    draw_test = ImageDraw.Draw(base)
    while True:
        font = get_font(font_size)
        left, top, right, bottom = draw_test.textbbox((0, 0), text, font=font)
        text_w, text_h = right - left, bottom - top
        if text_w <= width * 0.85 or font_size <= 12:
            break
        font_size -= 2

    # Transparent layer: the banner and text are drawn here, then merged onto the photo
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    banner_h = int(text_h * 2)
    banner_top = height - banner_h - int(height * 0.06)
    draw.rectangle([(0, banner_top), (width, banner_top + banner_h)], fill=(0, 0, 0, opacity))
    x = (width - text_w) / 2 - left
    y = banner_top + (banner_h - text_h) / 2 - top
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 235))

    return Image.alpha_composite(base, overlay).convert("RGB")


# ---------------------------------------------------------------------------
# 5. Saving
# ---------------------------------------------------------------------------
def save_image(img, path):

    if not is_supported(path):
        raise ValueError(f"Please save the image as {', '.join(SUPPORTED_EXTENSIONS)}.")
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        if path.lower().endswith(".png"):
            img.save(path, "PNG")
        else:
            img.convert("RGB").save(path, "JPEG", quality=92)
    except OSError as error:
        raise ValueError(f"The image could not be saved:\n{error}")
    return path


def suggested_filename(original_name, watermark_text=""):
    stem = os.path.splitext(os.path.basename(original_name))[0] or "photo"
    suffix = "_" + "_".join(watermark_text.lower().split()) if watermark_text else "_edited"
    return f"{stem}{suffix}.jpg"
