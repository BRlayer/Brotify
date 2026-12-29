
/**
 * Audio playback queue and player controls.
 */

const Player = {

    // ========================================
    // PLAYER STATE
    // ========================================

    audio: new Audio(),
    queue: [],
    current: null,

    shuffle: false,
    repeat: false,

    onChange: () => {},


    // ========================================
    // PLAYBACK
    // ========================================

    play(track) {
        this.current = track;

        this.audio.src = Api.getAudioUrl(track.id);

        this.audio.play().catch(() => {});

        this.onChange(track);
    },


    toggle() {
        if (!this.current) {
            return this.queue[0] && this.play(this.queue[0]);
        }

        this.audio.paused
            ? this.audio.play()
            : this.audio.pause();
    },


    // ========================================
    // QUEUE NAVIGATION
    // ========================================

    skip(step) {
        const length = this.queue.length;

        if (!length) return;

        let index = this.queue.findIndex(
            (track) => track.id === this.current?.id
        );

        if (this.shuffle && length > 1) {
            let randomIndex;

            do {
                randomIndex = Math.floor(Math.random() * length);
            } while (randomIndex === index);

            index = randomIndex;

        } else {
            index = index < 0
                ? 0
                : (index + step + length) % length;
        }

        this.play(this.queue[index]);
    },
};


// ========================================
// AUDIO EVENTS
// ========================================

Player.audio.addEventListener("ended", () => {

    if (Player.repeat) {
        Player.play(Player.current);
    } else {
        Player.skip(1);
    }

});
