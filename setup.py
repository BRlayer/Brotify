
"""
Configure the local music library.
"""

from pathlib import Path
from platformdirs import user_music_dir

from backend.settings import save_music_folder


def main():
    print("=== Brotify Setup ===\n")

    default_location = Path(user_music_dir()).expanduser()

    print("Where would you like to create your music folder?")

    while True:
        location = input(
            f"Location (Enter = {default_location}): "
        ).strip().strip("\"'")

        base_folder = Path(
            location or default_location
        ).expanduser()

        if not base_folder.is_dir():
            print("The selected location does not exist or is not a directory.\n")
            continue

        folder_name = (
            input("\nFolder name (Enter = Brotify): ").strip()
            or "Brotify"
        )

        music_folder = (base_folder / folder_name).resolve()

        try:
            music_folder.mkdir(parents=True, exist_ok=True)
            save_music_folder(music_folder)

        except OSError as error:
            print(f"\nUnable to create music folder: {error}\n")
            continue

        print("\nMusic folder created successfully!")
        print(f"Location: {music_folder}")
        break


if __name__ == "__main__":
    main()
