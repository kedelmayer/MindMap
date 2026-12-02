document.addEventListener("DOMContentLoaded", () => {
    const instructions = document.getElementById("spoken-instructions");
    const listenButton = document.getElementById("listen-instructions");
    const stopButton = document.getElementById("stop-instructions");
    const status = document.getElementById("audio-status");

    if (!instructions || !listenButton || !stopButton || !status) {
        return;
    }

    if (
        !("speechSynthesis" in window) ||
        !("SpeechSynthesisUtterance" in window)
    ) {
        listenButton.disabled = true;
        stopButton.disabled = true;
        status.textContent =
            "Audio instructions are unavailable in this browser. Please read the instructions above.";
        return;
    }

    const speech = window.speechSynthesis;
    let currentUtterance = null;

    function stopAudio() {
        currentUtterance = null;
        speech.cancel();
        listenButton.disabled = false;
        stopButton.disabled = true;
        status.textContent = "";
    }

    listenButton.addEventListener("click", () => {
        stopAudio();

        const text = instructions.textContent.replace(/\s+/g, " ").trim();
        if (!text) {
            return;
        }

        const utterance = new SpeechSynthesisUtterance(text);
        currentUtterance = utterance;

        utterance.lang = "en-US";
        utterance.rate = 0.9;

        listenButton.disabled = true;
        stopButton.disabled = false;
        status.textContent = "Reading instructions aloud.";

        utterance.onend = () => {
            if (currentUtterance !== utterance) {
                return;
            }

            currentUtterance = null;
            listenButton.disabled = false;
            stopButton.disabled = true;
            status.textContent = "Finished reading instructions.";
        };

        utterance.onerror = () => {
            if (currentUtterance !== utterance) {
                return;
            }

            currentUtterance = null;
            listenButton.disabled = false;
            stopButton.disabled = true;
            status.textContent =
                "Unable to play audio. Please read the instructions above.";
        };

        speech.speak(utterance);
    });

    stopButton.addEventListener("click", stopAudio);

    // Also stops audio when practice opens in a separate window.
    document.querySelectorAll("[data-stop-instructions]").forEach((link) => {
        link.addEventListener("click", stopAudio);
    });

    window.addEventListener("pagehide", stopAudio);
});