
"""Playlist management using folders inside the main music directory."""

import os
import shutil
from pathlib import Path

from backend import images
from backend.metadata import is_mp3


REMOVED_FOLDER_NAME = "Removed"


# ========================================
# PLAYLIST VALIDATION
# ========================================

def get_playlist_path(root: Path, name: str) -> Path:
    """Validate a playlist name and return its directory path."""

    name = name.strip()

    if (
        not name
        or len(name) > 60
        or name.startswith(".")
        or name.endswith(".")
        or name.casefold() == REMOVED_FOLDER_NAME.casefold()
        or any(
            char in '<>:"/\\|?*' or ord(char) < 32
            for char in name
        )
    ):
        raise ValueError("Invalid playlist name.")

    return root / name


# ========================================
# PLAYLIST CREATION
# ========================================

def create_playlist(root: Path, name: str) -> None:
    """Create a new playlist directory."""

    try:
        get_playlist_path(root, name).mkdir()

    except FileExistsError:
        raise ValueError(
            "A playlist or file with that name already exists."
        )


# ========================================
# TRACK MANAGEMENT
# ========================================

def add_track(root: Path, track: Path, playlist_name: str) -> None:
    """Add a track to a playlist without duplicating its data when possible."""

    destination = get_playlist_path(
        root,
        playlist_name
    ) / track.name

    if not destination.parent.is_dir():
        raise ValueError("The playlist does not exist.")

    if destination.exists():
        raise ValueError(
            "A track with that name already exists in the playlist."
        )

    try:
        os.link(track, destination)

    except OSError:
        shutil.copy2(track, destination)


def remove_track(root: Path, track: Path) -> None:
    """Remove a track from a playlist without losing its last copy."""

    if track.parent == root:
        raise ValueError("The track does not belong to a playlist.")

    folders = [
        root,
        *(
            path for path in root.iterdir()
            if path.is_dir()
            and not path.is_symlink()
            and path.name.casefold() != REMOVED_FOLDER_NAME.casefold()
        )
    ]

    has_another_copy = any(
        (folder / track.name).is_file()
        and folder != track.parent
        and (folder / track.name).stat().st_size == track.stat().st_size
        for folder in folders
    )

    if has_another_copy:
        track.unlink()

    elif not (root / track.name).exists():
        track.rename(root / track.name)

    else:
        raise ValueError(
            "A different file with that name already exists "
            "in the main music folder."
        )


def remove_main_track(root: Path, track: Path) -> None:
    """Move a track from the main library into the Removed folder."""

    if track.parent != root or not track.is_file() or not is_mp3(track):
        raise ValueError(
            "Only tracks in the main music folder can be removed this way."
        )

    removed_folder = root / REMOVED_FOLDER_NAME

    if removed_folder.is_symlink():
        raise ValueError("The Removed folder cannot be a symbolic link.")

    removed_folder.mkdir(exist_ok=True)

    destination = removed_folder / track.name

    if destination.exists():
        raise ValueError(
            "A file with that name already exists in the Removed folder."
        )

    # Move the audio file first.
    track.rename(destination)

    # Move its associated cover image, if one exists.
    images.transfer_image(track, removed_folder)


# ========================================
# PLAYLIST DELETION
# ========================================

def delete_playlist(root: Path, name: str) -> None:
    """Delete a playlist while preserving all unique tracks and their covers."""

    playlist_folder = get_playlist_path(root, name)

    if not playlist_folder.is_dir() or playlist_folder.is_symlink():
        raise ValueError("The playlist does not exist.")

    # ------------------------------------
    # PRESERVE TRACKS AND COVER IMAGES
    # ------------------------------------

    for track in list(playlist_folder.iterdir()):

        if track.is_file() and is_mp3(track):
            remove_track(root, track)
            images.transfer_image(track, root)

    # ------------------------------------
    # REMOVE PLAYLIST COVER
    # ------------------------------------

    images.delete_images(playlist_folder, "image")

    # ------------------------------------
    # REMOVE SYSTEM FILES
    # ------------------------------------

    system_files = (
        ".DS_Store",
        "Thumbs.db",
        "desktop.ini",
    )

    for filename in system_files:
        (playlist_folder / filename).unlink(missing_ok=True)

    # ------------------------------------
    # REMOVE PLAYLIST DIRECTORY
    # ------------------------------------

    if any(playlist_folder.iterdir()):
        raise ValueError(
            "The folder contains other files and cannot be deleted."
        )

    playlist_folder.rmdir()
