
"""
Permanently empty the Removed folder.
"""

import json
import shutil
from pathlib import Path


CONFIG_FILE = Path(__file__).resolve().parent / "config.json"
REMOVED_FOLDER_NAME = "Removed"


def load_music_folder() -> Path:
    """Load the music library directory from config.json."""

    try:
        data = json.loads(
            CONFIG_FILE.read_text(encoding="utf-8")
        )

        folder_value = (
            data.get("music_folder")
            or data.get("carpeta_musica")
        )

        if not folder_value:
            raise ValueError("No music folder is configured.")

        music_folder = Path(folder_value).expanduser()

        if not music_folder.is_dir():
            raise ValueError("The configured music folder does not exist.")

        return music_folder.resolve()

    except (OSError, ValueError, TypeError) as error:
        raise RuntimeError(
            f"Could not load the music folder: {error}"
        ) from error


def clear_removed() -> None:
    """Permanently delete the contents of the Removed folder."""

    music_folder = load_music_folder()
    removed_folder = music_folder / REMOVED_FOLDER_NAME

    if removed_folder.is_symlink():
        raise RuntimeError(
            "The Removed folder cannot be a symbolic link."
        )

    if not removed_folder.is_dir():
        print("The Removed folder does not exist. Nothing to delete.")
        return

    entries = list(removed_folder.iterdir())

    if not entries:
        print("The Removed folder is already empty.")
        return

    print(f"Files and folders to delete: {len(entries)}")
    print(f"Location: {removed_folder}")
    print("\nThis operation is permanent.")

    confirmation = input(
        f'Type "EMPTY" to permanently delete everything inside {REMOVED_FOLDER_NAME}: '
    )

    if confirmation != "EMPTY":
        print("Operation cancelled.")
        return

    for entry in entries:

        if entry.is_symlink() or entry.is_file():
            entry.unlink()

        elif entry.is_dir():
            shutil.rmtree(entry)

        else:
            entry.unlink()

    print("The Removed folder has been emptied.")


if __name__ == "__main__":
    try:
        clear_removed()

    except (RuntimeError, OSError) as error:
        print(f"Error: {error}")
