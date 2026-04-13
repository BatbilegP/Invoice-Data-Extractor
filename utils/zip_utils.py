"""ZIP archive utilities for bulk invoice extraction."""

import zipfile
from io import BytesIO

from utils.image_utils import SUPPORTED_IMAGE_TYPES

SUPPORTED_EXTENSIONS = {"pdf", *SUPPORTED_IMAGE_TYPES}
MAX_FILES = 50
MAX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024  # 100 MB


class ZipFile:
    """Wrapper to give extracted ZIP entries a .name attribute like UploadedFile."""

    def __init__(self, name: str, data: bytes) -> None:
        self.name = name
        self._buf = BytesIO(data)

    def read(self, *args: int) -> bytes:
        return self._buf.read(*args)

    def seek(self, pos: int, whence: int = 0) -> int:
        return self._buf.seek(pos, whence)


def is_valid_zip(uploaded_file: BytesIO) -> bool:
    """Check if the uploaded file is a valid ZIP archive."""
    try:
        uploaded_file.seek(0)
        valid = zipfile.is_zipfile(uploaded_file)
        uploaded_file.seek(0)
        return valid
    except Exception:
        return False
    finally:
        uploaded_file.seek(0)


def extract_files_from_zip(
    uploaded_zip: BytesIO,
) -> tuple[list[ZipFile], str | None]:
    """Extract supported files from a ZIP archive.

    Returns (files, error). error is a string message if limits are exceeded,
    otherwise None.
    """
    uploaded_zip.seek(0)
    try:
        with zipfile.ZipFile(uploaded_zip, "r") as zf:
            # Safety: check total uncompressed size
            total_size = sum(info.file_size for info in zf.infolist())
            if total_size > MAX_UNCOMPRESSED_BYTES:
                return [], f"ZIP too large: {total_size / 1024 / 1024:.0f} MB (max {MAX_UNCOMPRESSED_BYTES // 1024 // 1024} MB)."

            files: list[ZipFile] = []
            for info in zf.infolist():
                # Skip directories, hidden files, macOS resource forks
                if info.is_dir():
                    continue
                name = info.filename
                if name.startswith("__MACOSX/") or name.startswith("."):
                    continue
                basename = name.rsplit("/", 1)[-1]
                if basename.startswith("."):
                    continue

                ext = basename.rsplit(".", 1)[-1].lower() if "." in basename else ""
                if ext not in SUPPORTED_EXTENSIONS:
                    continue

                files.append(ZipFile(basename, zf.read(name)))

                if len(files) >= MAX_FILES:
                    return files, f"ZIP contains more than {MAX_FILES} supported files. Only the first {MAX_FILES} will be processed."

            return files, None
    except zipfile.BadZipFile:
        return [], "Invalid or corrupted ZIP file."
    finally:
        uploaded_zip.seek(0)
