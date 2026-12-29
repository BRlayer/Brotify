
"""
Start the local music player and open it in the browser.
"""

import webbrowser

from backend.settings import load_music_folder
from backend.server import create_server


def main():
    music_folder = load_music_folder()

    if music_folder is None:
        print(
            "No music folder has been configured yet.\n"
            "Run: python setup.py"
        )
        return

    server = create_server(music_folder)
    url = f"http://127.0.0.1:{server.server_port}"

    print(
        f"Music library: {music_folder}\n"
        f"Player: {url}\n"
        "Press Ctrl+C to exit."
    )

    webbrowser.open(url)

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("\nGoodbye.")

    finally:
        server.server_close()


if __name__ == "__main__":
    main()
