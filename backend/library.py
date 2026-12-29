
"""Scans the main music folder and its playlists (subfolders)."""

import hashlib
from pathlib import Path

from backend.metadata import is_mp3, read_tags
from backend import images


REMOVED_FOLDER_NAME = "Removed"


# ========================================
# DIRECTORY UTILITIES
# ========================================

def visible_files(folder: Path) -> list[Path]:
    """Return all non-hidden entries in a folder, sorted alphabetically."""

    return sorted(
        (path for path in folder.iterdir() if not path.name.startswith(".")),
        key=lambda path: path.name.lower()
    )


# ========================================
# MUSIC LIBRARY
# ========================================

class Library:

    def __init__(self, folder: Path):
        self.folder = folder
        self.paths: dict[str, Path] = {}
        self.images: dict[str, Path] = {}

    # ------------------------------------
    # TRACK PROCESSING
    # ------------------------------------

    def _build_track(self, path: Path, paths: dict) -> dict:
        """Build a track entry using its file information and metadata."""

        relative_path = path.relative_to(self.folder).as_posix()

        identifier = hashlib.sha1(
            relative_path.encode("utf-8", "surrogateescape")
        ).hexdigest()[:16]

        artist, separator, title = path.stem.partition(" - ")

        if not separator:
            artist, title = "Unknown Artist", path.stem

        track = {
            "id": identifier,
            "title": title,
            "artist": artist,
            "album": "",
            "key": f"{path.name}|{path.stat().st_size}",
        }

        track.update(read_tags(path))
        paths[identifier] = path

        return track

    # ------------------------------------
    # LIBRARY SCANNING
    # ------------------------------------

    def scan(self) -> dict:
        """Scan the main folder and all its playlists."""

        paths = {}
        image_paths = {}
        covers = {}

        all_tracks = {}
        playlists = {}

        skipped = 0
        images_by_key = {}

        entries = visible_files(self.folder)

        folders = [
            path
            for path in entries
            if (
                path.is_dir()
                and not path.is_symlink()
                and path.name.casefold() != REMOVED_FOLDER_NAME.casefold()
            )
        ]

        for folder in [self.folder, *folders]:

            is_root = folder == self.folder

            cover_name = "" if is_root else folder.name

            covers[cover_name] = self._image_url(
                folder,
                "image",
                image_paths
            )

            tracks = []

            for path in visible_files(folder):

                if (
                    not path.is_file()
                    or path.suffix.lower() in images.SUPPORTED_IMAGE_TYPES
                ):
                    continue

                if not is_mp3(path):
                    skipped += 1
                    continue

                track = self._build_track(path, paths)

                track["image"] = self._image_url(
                    folder,
                    path.stem,
                    image_paths
                )

                if track["image"]:
                    images_by_key.setdefault(
                        track["key"],
                        track["image"]
                    )

                tracks.append(track)

                all_tracks.setdefault(
                    track["key"],
                    track
                )

            if not is_root:
                playlists[folder.name] = tracks

        # --------------------------------
        # SHARED TRACK COVER IMAGES
        # --------------------------------

        all_playlist_tracks = [
            *all_tracks.values(),
            *(track for playlist in playlists.values() for track in playlist)
        ]

        for track in all_playlist_tracks:
            track["image"] = (
                track["image"]
                or images_by_key.get(track["key"])
            )

        # --------------------------------
        # UPDATE LIBRARY STATE
        # --------------------------------

        self.paths = paths
        self.images = image_paths

        return {
            "tracks": sorted(
                all_tracks.values(),
                key=lambda track: track["title"].lower()
            ),
            "playlists": playlists,
            "covers": covers,
            "skipped": skipped,
            "library_path": str(self.folder),
        }

    # ------------------------------------
    # IMAGE URL GENERATION
    # ------------------------------------

    def _image_url(
        self,
        folder: Path,
        name: str,
        image_paths: dict
    ) -> str | None:
        """Generate a URL for an image and register its file path."""

        image_path = images.find_image(folder, name)

        if not image_path:
            return None

        relative_path = image_path.relative_to(
            self.folder
        ).as_posix()

        identifier = hashlib.sha1(
            relative_path.encode("utf-8", "surrogateescape")
        ).hexdigest()[:16]

        image_paths[identifier] = image_path

        return f"/img/{identifier}?v={image_path.stat().st_mtime_ns}"
