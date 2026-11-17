document.addEventListener("DOMContentLoaded", function () {
    const map = document.getElementById("review-map");

    if (!map) {
        console.error("Review map not found.");
        return;
    }

    const mapWidth = Number(map.dataset.mapWidth);
    const mapHeight = Number(map.dataset.mapHeight);

    const turnData = map.querySelectorAll(".review-turn-data");

    turnData.forEach(function (turn) {
        const x = Number(turn.dataset.x);
        const y = Number(turn.dataset.y);
        const turnNumber = turn.dataset.turn;
        const isCorrect = turn.dataset.correct === "true";

        const circle = document.createElement("button");

        circle.type = "button";
        circle.classList.add("turn-marker");
        circle.style.left = (x / mapWidth * 100) + "%";
        circle.style.top = (y / mapHeight * 100) + "%";
        circle.style.backgroundColor = isCorrect ? "green" : "red";

        circle.title = "Turn " + turnNumber;
        circle.setAttribute("aria-label", "Show details for turn " + turnNumber);

        circle.addEventListener("click", function (event) {
            event.stopPropagation();

            const existingPopup = map.querySelector(".turn-popup");

            if (existingPopup &&
                existingPopup.dataset.turn === turnNumber) {
                existingPopup.remove();
                return;
            }

            if (existingPopup) {
                existingPopup.remove();
            }

            const popup = document.createElement("div");
            popup.classList.add("turn-popup");
            popup.dataset.turn = turnNumber;

            const title = document.createElement("h3");
            title.textContent = "Turn " + turnNumber;
            popup.appendChild(title);

            function addDetail(label, value) {
                const paragraph = document.createElement("p");
                paragraph.textContent = label + ": " + value;
                popup.appendChild(paragraph);
            }

            addDetail("Patient Answer", turn.dataset.answer);
            addDetail("Correct Answer", turn.dataset.correctAnswer);
            addDetail("Result", isCorrect ? "Correct" : "Incorrect");
            addDetail("Response Time", turn.dataset.responseTime + " ms");
            addDetail("Car Orientation", turn.dataset.orientation);
            addDetail("Timestamp", turn.dataset.timestamp);

            popup.style.left = (x / mapWidth * 100) + "%";
            popup.style.top = (y / mapHeight * 100) + "%";

            map.appendChild(popup);
        });

        map.appendChild(circle);
    });

    map.addEventListener("click", function (event) {
        if (!event.target.closest(".turn-popup")) {
            const popup = map.querySelector(".turn-popup");

            if (popup) {
                popup.remove();
            }
        }
    });
});