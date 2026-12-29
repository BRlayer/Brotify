
"""Folder and track cover image management."""

import shutil
from pathlib import Path


# ========================================
# CONSTANTS
# ========================================

SUPPORTED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB


# ========================================
# IMAGE DETECTION
# ========================================

def find_image(folder: Path, name: str) -> Path | None:
    """Find an image matching the given name inside a folder."""

    for file_path in folder.iterdir():
        if (
            file_path.is_file()
            and file_path.suffix.lower() in SUPPORTED_IMAGE_TYPES
            and file_path.stem.lower() == name.lower()
        ):
            return file_path

    return None


def get_image_extension(data: bytes) -> str:
    """Determine the image format using its file signature."""

    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"

    if data.startswith(b"\x89PNG"):
        return ".png"

    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"

    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"

    raise ValueError("The file is not a valid supported image.")


# ========================================
# IMAGE MANAGEMENT
# ========================================

def save_image(folder: Path, name: str, data: bytes) -> None:
    """Save an image, replacing any existing image with the same name."""

    extension = get_image_extension(data)

    while existing_image := find_image(folder, name):
        existing_image.unlink()

    destination = folder / f"{name}{extension}"
    destination.write_bytes(data)


def transfer_image(track: Path, root: Path) -> None:
    """Move a track's cover image to the root folder if necessary."""

    image = find_image(track.parent, track.stem)

    if image is None:
        return

    if not find_image(root, track.stem):
        shutil.copy2(image, root / image.name)

    image.unlink()


def delete_images(folder: Path, name: str) -> None:
    """Delete all images matching the given name from a folder."""

    while image := find_image(folder, name):
        image.unlink()
