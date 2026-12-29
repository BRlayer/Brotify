
/**
 * Backend communication and API requests.
 */

const Api = {

    // ========================================
    // HTTP REQUESTS
    // ========================================

    async request(url, data) {
        const response = await fetch(
            url,
            data && {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(data),
            }
        );

        const json = await response.json();

        if (!response.ok) {
            throw new Error(json.error);
        }

        return json;
    },


    // ========================================
    // MUSIC LIBRARY
    // ========================================

    getTracks: () => Api.request("/api/tracks"),


    // ========================================
    // AUDIO
    // ========================================

    getAudioUrl: (id) => `/audio/${id}`,
};
