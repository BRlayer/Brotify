
/**
 * Main application interface.
 * Handles the music library, playlists, search and player controls.
 */

// ========================================
// DOM UTILITIES
// ========================================

const $ = (id) => document.getElementById(id);

function createElement(tag, className, text = "") {
    const element = document.createElement(tag);

    element.className = className;
    element.textContent = text;

    return element;
}

function formatTime(seconds) {
    return Number.isFinite(seconds)
        ? `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`
        : "0:00";
}

function setCover(element, url) {
    element.style.backgroundImage = url
        ? `url("${url}")`
        : "";

    element.textContent = url ? "" : "♪";
}

function getHue(text) {
    return [...text].reduce(
        (value, character) =>
            (value * 31 + character.charCodeAt(0)) % 360,
        7
    );
}


// ========================================
// APPLICATION STATE
// ========================================

let tracks = [];
let playlists = {};
let covers = {};

let currentView = null;
let imageTarget = {};


// ========================================
// LIBRARY FILTERING
// ========================================

function getCurrentTracks() {
    return currentView === null
        ? tracks
        : playlists[currentView] || [];
}

function getFilteredTracks() {
    const query = $("search").value.toLowerCase();

    return getCurrentTracks().filter((track) =>
        `${track.title} ${track.artist} ${track.album}`
            .toLowerCase()
            .includes(query)
    );
}


// ========================================
// API ACTIONS
// ========================================

async function performAction(url, data) {
    try {
        await Api.request(url, data);

        $("notification").textContent = "";

        await loadLibrary();

        return true;

    } catch (error) {
        $("notification").textContent = error.message;

        return false;
    }
}


// ========================================
// TRACK LIST
// ========================================

function createTrackRow(track, queue) {
    const item = createElement(
        "li",
        track.key === Player.current?.key ? "active" : ""
    );

    // ------------------------------------
    // TRACK BUTTON
    // ------------------------------------

    const trackButton = createElement("button", "track-button");

    const cover = createElement("div", "cover", "♪");

    cover.style.setProperty(
        "--hue",
        getHue(track.key)
    );

    setCover(cover, track.image);

    const info = createElement("div", "info");

    info.append(
        createElement("strong", "", track.title),
        createElement(
            "span",
            "",
            track.album
                ? `${track.artist}, ${track.album}`
                : track.artist
        )
    );

    trackButton.append(cover, info);

    trackButton.onclick = () => {
        Player.queue = queue;
        Player.play(track);
    };

    item.append(trackButton);

    // ------------------------------------
    // ADD TO PLAYLIST
    // ------------------------------------

    const availablePlaylists = Object.keys(playlists).filter(
        (name) =>
            !playlists[name].some(
                (existingTrack) => existingTrack.key === track.key
            )
    );

    if (availablePlaylists.length) {
        const menu = createElement("select", "");

        menu.setAttribute(
            "aria-label",
            `Add ${track.title} to a playlist`
        );

        menu.add(new Option("Add to...", ""));

        availablePlaylists.forEach((name) => {
            menu.add(new Option(name, name));
        });

        menu.onchange = () => {
            if (menu.value) {
                performAction("/api/add-track", {
                    id: track.id,
                    playlist_name: menu.value
                });
            }
        };

        item.append(menu);
    }

    // ------------------------------------
    // UPLOAD COVER
    // ------------------------------------

    const uploadButton = createElement(
        "button",
        "",
        "Image"
    );

    uploadButton.onclick = () => {
        selectImage({ id: track.id });
    };

    item.append(uploadButton);

    // ------------------------------------
    // DELETE COVER
    // ------------------------------------

    if (track.image) {
        const deleteCoverButton = createElement(
            "button",
            "",
            "Delete image"
        );

        deleteCoverButton.onclick = () => {
            if (confirm(`Delete the cover for "${track.title}"?`)) {
                performAction("/api/delete-image", {
                    id: track.id
                });
            }
        };

        item.append(deleteCoverButton);
    }

    // ------------------------------------
    // REMOVE TRACK
    // ------------------------------------

    const removeButton = createElement(
        "button",
        "",
        "Remove"
    );

    if (currentView === null) {

        // Move a track from the main library to Removed.
        removeButton.onclick = () => {

            if (
                !confirm(
                    `Move "${track.title}" to the Removed folder?`
                )
            ) {
                return;
            }

            performAction("/api/remove-main-track", {
                id: track.id
            });
        };

        item.append(removeButton);

    } else {

        // Remove a track from a regular playlist.
        removeButton.onclick = () => {
            performAction("/api/remove-track", {
                id: track.id
            });
        };

        item.append(removeButton);
    }

    return item;
}


// ========================================
// INTERFACE RENDERING
// ========================================

function renderInterface() {

    // ------------------------------------
    // PLAYLIST SIDEBAR
    // ------------------------------------

    $("playlists").replaceChildren(
        ...[null, ...Object.keys(playlists)].map((name) => {

            const viewName = name ?? "All tracks";
            const button = createElement("button", "");

            const thumb = createElement("div", "cover", "♪");
            thumb.style.setProperty("--hue", getHue(viewName));
            setCover(thumb, covers[name ?? ""]);

            const label = createElement("span", "", viewName);

            button.append(thumb, label);

            button.setAttribute(
                "aria-current",
                name === currentView
            );

            button.onclick = () => {
                currentView = name;
                renderInterface();
            };

            return button;
        })
    );


    // ------------------------------------
    // CURRENT VIEW
    // ------------------------------------

    const viewName = currentView ?? "All tracks";
    const hue = getHue(viewName);

    $("view-title").textContent = viewName;

    document.querySelector("main").style.setProperty(
        "--hue",
        hue
    );

    $("cover").style.setProperty(
        "--hue",
        hue
    );

    setCover(
        $("cover"),
        covers[currentView ?? ""]
    );

    $("remove-cover").hidden = !covers[currentView ?? ""];
    $("delete-playlist").hidden = currentView === null;

    // ------------------------------------
    // CURRENT TRACK COVER
    // ------------------------------------

    const playingTrack = tracks.find(
        (track) => track.key === Player.current?.key
    );

    if (playingTrack) {
        setCover(
            $("current-cover"),
            playingTrack.image
        );
    }

    // ------------------------------------
    // TRACK COUNT
    // ------------------------------------

    $("status").textContent =
        `${getCurrentTracks().length} tracks`;

    // ------------------------------------
    // TRACK LIST
    // ------------------------------------

    const queue = getFilteredTracks();

    $("track-list").replaceChildren(
        ...queue.map((track) =>
            createTrackRow(track, queue)
        )
    );
}


// ========================================
// LIBRARY LOADING
// ========================================

async function loadLibrary() {
    try {
        const data = await Api.getTracks();

        ({
            tracks,
            playlists,
            covers
        } = data);

        if (
            currentView !== null
            && !(currentView in playlists)
        ) {
            currentView = null;
        }

        if (!Player.current) {
            Player.queue = tracks;
        }

        renderInterface();

        if (!tracks.length) {
            $("status").textContent =
                `Copy .mp3 files to ${data.library_path} and refresh.`;
        }

    } catch {
        $("notification").textContent =
            "Unable to connect. Check that main.py is still running.";
    }
}


// ========================================
// PLAYLIST CREATION
// ========================================

$("new-playlist").onsubmit = async (event) => {
    event.preventDefault();

    const name = $("playlist-name").value.trim();

    if (
        await performAction("/api/playlists", {
            name
        })
    ) {
        $("playlist-name").value = "";
        currentView = name;

        renderInterface();
    }
};


// ========================================
// PLAY ALL TRACKS
// ========================================

$("play-all").onclick = () => {
    Player.queue = getFilteredTracks();

    if (Player.queue.length) {
        Player.play(Player.queue[0]);
    }
};


// ========================================
// PLAYER EVENTS
// ========================================

Player.onChange = (track) => {

    $("track-title").textContent = track.title;
    $("track-artist").textContent = track.artist;

    $("current-cover").style.setProperty(
        "--hue",
        getHue(track.key)
    );

    renderInterface();
};


// ========================================
// AUDIO CONFIGURATION
// ========================================

const audio = Player.audio;

audio.volume = 0.8;

audio.onplay = () => {
    $("play-pause").textContent = "⏸";
};

audio.onpause = () => {
    $("play-pause").textContent = "▶";
};

audio.ondurationchange = () => {
    $("duration").textContent = formatTime(audio.duration);
};

audio.ontimeupdate = () => {

    $("current-time").textContent = formatTime(audio.currentTime);

    $("progress-bar").value = audio.duration
        ? (audio.currentTime / audio.duration) * 100
        : 0;
};


// ========================================
// PLAYER CONTROLS
// ========================================

// Playback progress
$("progress-bar").oninput = (event) => {
    if (audio.duration) {
        audio.currentTime =
            (event.target.value / 100) * audio.duration;
    }
};

// Volume
$("volume").oninput = (event) => {
    audio.volume = event.target.value;
};

// Playback buttons
$("play-pause").onclick = () => Player.toggle();

$("previous").onclick = () => Player.skip(-1);

$("next").onclick = () => Player.skip(1);


// ========================================
// PLAYBACK MODES
// ========================================

for (const mode of ["shuffle", "repeat"]) {

    $(mode).onclick = () => {

        Player[mode] = !Player[mode];

        $(mode).setAttribute(
            "aria-pressed",
            Player[mode]
        );
    };
}


// ========================================
// SEARCH AND LIBRARY REFRESH
// ========================================

$("search").oninput = renderInterface;

$("refresh").onclick = loadLibrary;


// ========================================
// IMAGE MANAGEMENT
// ========================================

function selectImage(target) {
    imageTarget = target;

    $("image-file").click();
}


// ------------------------------------
// COVER IMAGE SELECTION
// ------------------------------------

$("change-cover").onclick = () => {
    selectImage({
        playlist: currentView ?? ""
    });
};


// ------------------------------------
// IMAGE UPLOAD
// ------------------------------------

$("image-file").onchange = async () => {

    const file = $("image-file").files[0];

    $("image-file").value = "";

    if (!file) return;

    try {

        if (file.size > 10 * 1024 * 1024) {
            throw new Error(
                "The image must be smaller than 10 MB."
            );
        }

        const response = await fetch(
            `/api/image?${new URLSearchParams(imageTarget)}`,
            {
                method: "POST",
                body: file
            }
        );

        if (!response.ok) {
            throw new Error(
                (await response.json()).error
            );
        }

        $("notification").textContent = "";

        await loadLibrary();

    } catch (error) {
        $("notification").textContent = error.message;
    }
};


// ------------------------------------
// DELETE PLAYLIST COVER
// ------------------------------------

$("remove-cover").onclick = () => {

    if (confirm("Delete this cover?")) {
        performAction("/api/delete-image", {
            playlist_name: currentView ?? ""
        });
    }
};


// ========================================
// PLAYLIST DELETION
// ========================================

$("delete-playlist").onclick = async () => {

    if (
        !confirm(
            `Delete the playlist "${currentView}"? Tracks will be preserved.`
        )
    ) {
        return;
    }

    if (
        await performAction("/api/delete-playlist", {
            name: currentView
        })
    ) {
        Player.queue = tracks;

    } else {
        await loadLibrary();
    }
};


// ========================================
// APPLICATION INITIALIZATION
// ========================================

loadLibrary();
