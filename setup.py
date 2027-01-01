
"""
Configure the local music library.
"""

from pathlib import Path
from platformdirs import user_music_dir

from backend.settings import save_music_folder


def main():
    print("=== Local Music Player Setup ===\n")

    default_folder = Path(user_music_dir()).expanduser()

    print(f"Default music folder: {default_folder}")
    location = input(
        "\nMusic folder (Enter to use the default): "
    ).strip().strip("\"'")

    music_folder = (
        Path(location).expanduser()
        if location
        else default_folder
    ).resolve()

    try:
        music_folder.mkdir(parents=True, exist_ok=True)
        save_music_folder(music_folder)

    except OSError as error:
        print(f"\nUnable to configure music folder: {error}")
        return

    print(f"\nMusic folder configured successfully:")
    print(music_folder)


if __name__ == "__main__":
    main()
