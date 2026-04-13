"""Image validation utilities for invoice extraction."""

import base64
from io import BytesIO

SUPPORTED_IMAGE_TYPES = {"png", "jpg", "jpeg", "webp"}

MIME_TYPES = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
}


def is_valid_image(uploaded_file: BytesIO) -> bool:
    """Check if the uploaded file looks like a valid image by reading its header."""
    try:
        uploaded_file.seek(0)
        header = uploaded_file.read(16)
        uploaded_file.seek(0)
        if len(header) < 4:
            return False
        # PNG magic bytes
        if header[:8] == b"\x89PNG\r\n\x1a\n":
            return True
        # JPEG magic bytes
        if header[:3] == b"\xff\xd8\xff":
            return True
        # WEBP magic bytes
        if header[:4] == b"RIFF" and header[8:12] == b"WEBP":
            return True
        return False
    except Exception:
        return False
    finally:
        uploaded_file.seek(0)


def image_to_base64(uploaded_file: BytesIO) -> str:
    """Read an uploaded image file and return its base64-encoded content."""
    uploaded_file.seek(0)
    data = uploaded_file.read()
    uploaded_file.seek(0)
    return base64.standard_b64encode(data).decode("utf-8")


def get_mime_type(filename: str) -> str:
    """Return the MIME type for a given filename based on its extension."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return MIME_TYPES.get(ext, "image/png")
