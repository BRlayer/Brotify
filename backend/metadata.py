
"""Basic ID3v2 tag reading and MP3 file validation."""

from pathlib import Path


# ========================================
# CONSTANTS
# ========================================

SUPPORTED_ENCODINGS = (
    "latin-1",
    "utf-16",
    "utf-16-be",
    "utf-8",
)


# ========================================
# MP3 VALIDATION
# ========================================

def is_mp3(file_path: Path) -> bool:
    """Validate an MP3 file using its extension and file signature."""

    if file_path.suffix.lower() != ".mp3":
        return False

    try:
        with file_path.open("rb") as file:
            header = file.read(3)

    except OSError:
        return False

    return (
        header == b"ID3"
        or (
            len(header) >= 2
            and header[0] == 0xFF
            and header[1] & 0xE0 == 0xE0
        )
    )


# ========================================
# BINARY DATA UTILITIES
# ========================================

def _decode_integer(data: bytes, bits: int) -> int:
    """Decode an integer from a sequence of bytes."""

    value = 0

    for byte in data:
        value = (value << bits) | byte

    return value


# ========================================
# ID3 METADATA READING
# ========================================

def read_tags(file_path: Path) -> dict:
    """Read basic title, artist and album information from ID3v2 tags."""

    metadata = {}

    frame_names = {
        b"TIT2": "title",
        b"TPE1": "artist",
        b"TALB": "album",
    }

    try:
        with file_path.open("rb") as file:

            header = file.read(10)

            if (
                len(header) < 10
                or header[:3] != b"ID3"
                or header[3] not in (3, 4)
            ):
                return metadata

            tag_size = _decode_integer(header[6:10], 7)
            tag_data = file.read(min(tag_size, 2_000_000))

    except OSError:
        return metadata

    # ------------------------------------
    # FRAME PROCESSING
    # ------------------------------------

    position = 0

    while position + 10 <= len(tag_data):

        frame_id = tag_data[position:position + 4]

        frame_size = _decode_integer(
            tag_data[position + 4:position + 8],
            7 if header[3] == 4 else 8
        )

        if not frame_id.strip(b"\0") or frame_size <= 0:
            break

        frame_data = tag_data[
            position + 10:position + 10 + frame_size
        ]

        if (
            frame_id in frame_names
            and frame_data
            and frame_data[0] < len(SUPPORTED_ENCODINGS)
        ):
            encoding = SUPPORTED_ENCODINGS[frame_data[0]]

            text = frame_data[1:].decode(
                encoding,
                errors="replace"
            )

            text = text.split("\0")[0].strip()

            if text:
                metadata[frame_names[frame_id]] = text

        position += 10 + frame_size

    return metadata
