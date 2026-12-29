# Brotify

A local music player built with Python, HTML, CSS and JavaScript. Play and organize your own music library directly from your computer, without requiring a Spotify account or a cloud service.

## Features

- **Local music library:** scan and play MP3 files stored on your computer.
- **Playlists:** create and manage playlists using folders inside your music directory.
- **Audio streaming:** stream local audio through the built-in server.
- **Album artwork:** detect and manage cover images.
- **Search:** find tracks in your music library.
- **Playback controls:** play, pause, skip, shuffle and repeat.
- **Track management:** add tracks to playlists and remove tracks from the main library.
- **Removed folder:** removed tracks are moved to a separate `Removed` folder instead of being immediately deleted.

## Requirements

- Python 3.10 or newer.
- A web browser.
- Git (only required if cloning the repository).

The application currently uses Python's standard library and does not require additional Python packages.

## Installation

### 1. Download the project

Clone the repository:

```bash
git clone https://github.com/BRlayer/Brotify
cd Brotify
```

Alternatively, download the project as a ZIP file and extract it.

### 2. Configure your music library

Run the setup script:

```bash
python3 setup.py
```

Follow the instructions to select your music directory.

The configuration is stored in `config.json`.

### 3. Start the application

Run:

```bash
python3 main.py
```

The application will start its local server. Open the address displayed in the terminal in your web browser.

To stop the application, press `Ctrl+C` in the terminal.

## Downloading Music with yt-dlp

This player does not include a music download service. You can use [yt-dlp](https://github.com/yt-dlp/yt-dlp) to download audio from supported websites and save it to your local music directory.

### Installing yt-dlp

On Debian-based distributions, you can install it with:

```bash
sudo apt update
sudo apt install yt-dlp ffmpeg
```

You can also follow the installation instructions in the official yt-dlp repository to get a more recent version.

### Downloading a song

Example:

```bash
yt-dlp -x --audio-format mp3 --embed-metadata \
    -o "/path/to/Music/%(title)s.%(ext)s" \
    "VIDEO_URL"
```

Replace `/path/to/Music/` with your configured music directory and `VIDEO_URL` with the URL of the content you want to download.

`ffmpeg` is required for audio extraction and conversion.

**Note:** This project does not support Online piracy.

## Music Metadata

The player reads metadata embedded in MP3 files to identify information such as:

- Track title
- Artist
- Album

Some songs may appear with **Unknown Artist** or incomplete information. This usually happens because the audio file does not contain the correct metadata, or the source does not provide it.

The player cannot always determine the artist from the filename alone.

### Editing metadata manually

You can use an external tag editor such as [Kid3](https://kid3.kde.org/) to edit the metadata of your music files.

For example, make sure the following fields are correctly filled in:

| Field | Description |
|---|---|
| Title | Song title |
| Artist | Main artist or performer |
| Album | Album name |

After saving the changes, refresh the music library in the player.

### Future metadata editor

An integrated metadata editor may be considered in a future version, allowing users to modify track information directly inside the application.

However, this is **not a development priority at the moment**.

## Managing Your Music Library

The player uses the selected music directory as its main library.

Regular subdirectories can be detected as playlists. The `Removed` directory is reserved for tracks removed from the main library and is not treated as a regular playlist.

### Removed folder

When a track is removed from the main library, it is moved to:

```text
Music/
├── Track.mp3
├── Another_Track.mp3
├── My Playlist/
└── Removed/
    └── Removed_Track.mp3
```

Tracks inside `Removed` are excluded from the regular library scan.

To permanently empty this folder, run the separate cleanup script from the project directory:

```bash
python3 clear_removed.py
```

The script asks for confirmation before permanently deleting its contents.

**Warning:** This operation cannot be undone.

## Project Structure

```text
spotify_local/
├── backend/
│   ├── images.py
│   ├── library.py
│   ├── metadata.py
│   ├── playlists.py
│   ├── server.py
│   ├── settings.py
│   └── streaming.py
├── frontend/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   ├── api.js
│   │   ├── app.js
│   │   └── player.js
│   └── index.html
├── config.json
├── setup.py
├── main.py
├── clear_removed.py
└── README.md
```

## Development Status

This project is under active development. Features and internal behavior may change between versions.

Some ideas may be considered for future releases, but they are not guaranteed to be implemented.