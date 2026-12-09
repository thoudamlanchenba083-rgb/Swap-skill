import io
import uuid
from zoneinfo import ZoneInfo, available_timezones

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, UnidentifiedImageError
from rest_framework.exceptions import ValidationError

_TIMEZONES = None


def validate_timezone(value: str) -> str:
    global _TIMEZONES
    if _TIMEZONES is None:
        _TIMEZONES = available_timezones()
    if value not in _TIMEZONES:
        raise ValidationError("Enter a valid IANA timezone, e.g. 'Asia/Kolkata'.")
    ZoneInfo(value)
    return value


def process_avatar(upload) -> tuple[ContentFile, str]:
    """Validate an uploaded image and return a clean re-encoded copy + file extension.

    The real image format is detected from the bytes (the client-supplied content type and
    file name are not trusted). Re-encoding drops EXIF and any appended payloads.
    """
    if upload.size > settings.AVATAR_MAX_BYTES:
        raise ValidationError({"avatar": ["Image must be 2 MB or smaller."]})

    try:
        Image.MAX_IMAGE_PIXELS = settings.AVATAR_MAX_PIXELS
        with Image.open(upload) as probe:
            fmt = probe.format
            probe.verify()
        upload.seek(0)
        with Image.open(upload) as img:
            if fmt not in settings.AVATAR_ALLOWED_TYPES:
                raise ValidationError({"avatar": ["Only JPEG, PNG or WebP images are allowed."]})
            img.load()
            img.thumbnail((settings.AVATAR_MAX_DIMENSION, settings.AVATAR_MAX_DIMENSION))
            if fmt == "JPEG" and img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            buffer = io.BytesIO()
            img.save(buffer, format=fmt)
    except ValidationError:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError, ValueError):
        raise ValidationError({"avatar": ["Upload a valid JPEG, PNG or WebP image."]}) from None

    ext = settings.AVATAR_ALLOWED_TYPES[fmt]
    return ContentFile(buffer.getvalue(), name=f"{uuid.uuid4().hex}.{ext}"), ext
