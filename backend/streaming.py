
"""Chunk-based audio streaming with HTTP Range request support."""

import re


# ========================================
# CONSTANTS
# ========================================

CHUNK_SIZE = 65_536


# ========================================
# HTTP RANGE HANDLING
# ========================================

def calculate_range(
    range_header: str | None,
    total_size: int
) -> tuple[int, int, bool] | None:
    """
    Calculate the requested byte range.

    Returns:
        (start, end, is_partial), or None if the range is invalid.
    """

    match = re.fullmatch(
        r"bytes=(\d*)-(\d*)",
        range_header or ""
    )

    if not match or not any(match.groups()):
        return 0, total_size - 1, False

    start_value, end_value = match.groups()

    if start_value:
        start = int(start_value)
        end = (
            min(int(end_value), total_size - 1)
            if end_value
            else total_size - 1
        )

    else:
        start = max(total_size - int(end_value), 0)
        end = total_size - 1

    return (
        (start, end, True)
        if start <= end
        else None
    )


# ========================================
# AUDIO STREAMING
# ========================================

def stream_audio(request, file_path):
    """Stream an audio file using HTTP byte ranges."""

    total_size = file_path.stat().st_size

    byte_range = calculate_range(
        request.headers.get("Range"),
        total_size
    )

    # ------------------------------------
    # INVALID RANGE
    # ------------------------------------

    if byte_range is None:
        request.send_response(416)

        request.send_header(
            "Content-Range",
            f"bytes */{total_size}"
        )

        request.send_header(
            "Content-Length",
            "0"
        )

        request.end_headers()
        return

    start, end, is_partial = byte_range

    remaining = end - start + 1

    # ------------------------------------
    # RESPONSE HEADERS
    # ------------------------------------

    request.send_response(
        206 if is_partial else 200
    )

    request.send_header(
        "Content-Type",
        "audio/mpeg"
    )

    request.send_header(
        "Accept-Ranges",
        "bytes"
    )

    request.send_header(
        "Content-Length",
        str(remaining)
    )

    if is_partial:
        request.send_header(
            "Content-Range",
            f"bytes {start}-{end}/{total_size}"
        )

    request.end_headers()

    # ------------------------------------
    # STREAM FILE IN CHUNKS
    # ------------------------------------

    with file_path.open("rb") as file:

        file.seek(start)

        while remaining > 0:

            chunk = file.read(
                min(CHUNK_SIZE, remaining)
            )

            if not chunk:
                break

            request.wfile.write(chunk)
            remaining -= len(chunk)
