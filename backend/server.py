
"""Local HTTP server: API, audio streaming and frontend files."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from backend import images, playlists
from backend.library import Library
from backend.streaming import stream_audio


# ========================================
# CONFIGURATION
# ========================================

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

STATIC_FILES = {
    "/": ("index.html", "text/html"),
    "/css/styles.css": ("css/styles.css", "text/css"),
    "/js/api.js": ("js/api.js", "text/javascript"),
    "/js/player.js": ("js/player.js", "text/javascript"),
    "/js/app.js": ("js/app.js", "text/javascript"),
}

DEFAULT_PORT = 8765
MAX_JSON_SIZE = 10_000

LOCAL_HOSTS = ("127.0.0.1", "localhost")


# ========================================
# HTTP REQUEST HANDLER
# ========================================

class RequestHandler(BaseHTTPRequestHandler):
    """Handle API requests, audio streaming and static files."""

    library: Library

    # ------------------------------------
    # GET REQUESTS
    # ------------------------------------

    def do_GET(self):
        """Handle API, audio, image and frontend requests."""

        route = urlparse(self.path).path

        host = self.headers.get("Host", "").split(":")[0]

        if host not in LOCAL_HOSTS:
            return self.send_error(403)

        try:

            if route == "/api/tracks":
                response = json.dumps(
                    self.library.scan()
                ).encode()

                self._respond(response, "application/json")

            elif route.startswith("/audio/"):

                identifier = route.removeprefix("/audio/")
                file_path = self.library.paths.get(identifier)

                if file_path and file_path.is_file():
                    stream_audio(self, file_path)

                else:
                    self.send_error(404)

            elif route.startswith("/img/"):

                identifier = route.removeprefix("/img/")
                file_path = self.library.images.get(identifier)

                if file_path and file_path.is_file():
                    mime_type = images.SUPPORTED_IMAGE_TYPES[
                        file_path.suffix.lower()
                    ]

                    self._respond(
                        file_path.read_bytes(),
                        mime_type
                    )

                else:
                    self.send_error(404)

            elif route in STATIC_FILES:

                filename, mime_type = STATIC_FILES[route]

                content = (
                    FRONTEND_DIR / filename
                ).read_bytes()

                self._respond(
                    content,
                    f"{mime_type}; charset=utf-8"
                )

            else:
                self.send_error(404)

        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError
        ):
            pass

    # ------------------------------------
    # POST REQUESTS
    # ------------------------------------

    def do_POST(self):
        """Handle playlist, track and image management requests."""

        host = self.headers.get("Host", "")

        if (
            host.split(":")[0] not in LOCAL_HOSTS
            or self.headers.get("Origin") != f"http://{host}"
        ):
            return self.send_error(403)

        url = urlparse(self.path)
        route = url.path

        if route == "/api/image":
            return self._upload_image(
                parse_qs(url.query, keep_blank_values=True)
            )

        try:
            content_length = min(
                int(self.headers.get("Content-Length", 0)),
                MAX_JSON_SIZE
            )

            data = json.loads(
                self.rfile.read(content_length)
            )

            root = self.library.folder

            # ----------------------------
            # PLAYLIST CREATION
            # ----------------------------

            if route == "/api/playlists":
                playlists.create_playlist(
                    root,
                    data["name"]
                )

            # ----------------------------
            # TRACK MANAGEMENT
            # ----------------------------

            elif route in (
                "/api/add-track",
                "/api/remove-track",
                "/api/remove-main-track",
            ):

                track = self.library.paths[data["id"]]

                if route == "/api/add-track":
                    playlists.add_track(
                        root,
                        track,
                        data["playlist_name"]
                    )

                elif route == "/api/remove-track":
                    playlists.remove_track(
                        root,
                        track
                    )

                    images.transfer_image(
                        track,
                        root
                    )

                else:
                    playlists.remove_main_track(
                        root,
                        track
                    )

            # ----------------------------
            # PLAYLIST DELETION
            # ----------------------------

            elif route == "/api/delete-playlist":
                playlists.delete_playlist(
                    root,
                    data["name"]
                )

            # ----------------------------
            # IMAGE DELETION
            # ----------------------------

            elif route == "/api/delete-image":

                if "id" in data:

                    track = self.library.paths[data["id"]]
                    track_size = track.stat().st_size

                    for file_path in list(self.library.paths.values()):

                        if (
                            file_path.name == track.name
                            and file_path.stat().st_size == track_size
                        ):
                            images.delete_images(
                                file_path.parent,
                                file_path.stem
                            )

                else:
                    playlist_name = data["playlist_name"]

                    folder = (
                        playlists.get_playlist_path(root, playlist_name)
                        if playlist_name
                        else root
                    )

                    images.delete_images(
                        folder,
                        "image"
                    )

            else:
                return self.send_error(404)

            self._respond(b"{}", "application/json")

        except ValueError as error:
            self._respond(
                json.dumps({"error": str(error)}).encode(),
                "application/json",
                400
            )

        except (KeyError, OSError):
            self._respond(
                b'{"error": "Operation failed. Refresh the library."}',
                "application/json",
                400
            )

    # ====================================
    # RESPONSE UTILITIES
    # ====================================

    def _respond(
        self,
        body: bytes,
        content_type: str,
        status_code: int = 200
    ):
        """Send an HTTP response with the appropriate headers."""

        self.send_response(status_code)

        self.send_header(
            "Content-Type",
            content_type
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        """Disable default HTTP request logging."""
        pass

    # ====================================
    # IMAGE UPLOAD
    # ====================================

    def _upload_image(self, parameters):
        """Upload a cover image for a track or playlist."""

        try:
            content_length = int(
                self.headers.get("Content-Length", 0)
            )

            if not 0 < content_length <= images.MAX_IMAGE_SIZE:
                raise ValueError(
                    "The image must be smaller than 10 MB."
                )

            image_data = self.rfile.read(content_length)
            root = self.library.folder

            if "id" in parameters:

                track = self.library.paths[
                    parameters["id"][0]
                ]

                track_size = track.stat().st_size

                for file_path in list(self.library.paths.values()):

                    if (
                        file_path.name == track.name
                        and file_path.stat().st_size == track_size
                    ):
                        images.save_image(
                            file_path.parent,
                            file_path.stem,
                            image_data
                        )

            else:
                playlist_name = parameters["playlist"][0]

                folder = (
                    playlists.get_playlist_path(root, playlist_name)
                    if playlist_name
                    else root
                )

                images.save_image(
                    folder,
                    "image",
                    image_data
                )

            self._respond(
                b"{}",
                "application/json"
            )

        except ValueError as error:
            self._respond(
                json.dumps({"error": str(error)}).encode(),
                "application/json",
                400
            )

        except (KeyError, OSError):
            self._respond(
                b'{"error": "Unable to save the image."}',
                "application/json",
                400
            )


# ========================================
# SERVER INITIALIZATION
# ========================================

def create_server(
    folder: Path,
    port: int = DEFAULT_PORT
) -> ThreadingHTTPServer:
    """Initialize the music library and start the local HTTP server."""

    RequestHandler.library = Library(folder)

    RequestHandler.library.scan()

    try:
        return ThreadingHTTPServer(
            ("127.0.0.1", port),
            RequestHandler
        )

    except OSError:
        return ThreadingHTTPServer(
            ("127.0.0.1", 0),
            RequestHandler
        )
