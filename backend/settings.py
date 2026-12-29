
"""
Configuration management for the local music player.
"""

import json
from pathlib import Path


CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.json"


def save_music_folder(folder: Path) -> None:
    """Save the music library directory."""

    data = {
        "music_folder": str(folder.resolve())
    }

    CONFIG_FILE.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )


def load_music_folder() -> Path | None:
    """Load the music library directory."""

    try:
        data = json.loads(
            CONFIG_FILE.read_text(encoding="utf-8")
        )

        folder = Path(data["music_folder"])

    except (OSError, ValueError, KeyError, TypeError):
        return None

    return folder if folder.is_dir() else None
