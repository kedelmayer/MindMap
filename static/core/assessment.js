document.addEventListener("DOMContentLoaded", function () {
    const map = document.getElementById("map");
    const car = document.getElementById("car");
    const form = document.getElementById("answer-form");
    const answerInput = document.getElementById("answer");
    const turnIdInput = document.getElementById("turn_id");
    const latencyInput = document.getElementById("latency_ms");
    //const question = document.getElementById("question");
    const buttons = document.querySelectorAll(".answer-button");
    const progress = document.querySelector(".progress");
    const feedback = document.getElementById("feedback");
    const status = document.getElementById("transition-status");

    const say = (message) => {
        if (status) {
            status.textContent = message;
        }
    };

    const wait = (ms) =>
        new Promise((resolve) => setTimeout(resolve, ms));

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    let finishing = false;

    if (!feedback) {
        console.error("Feedback element is missing.");
        return;
    }

    if (!map || !car || !form) {
        console.error("Required assessment elements are missing.");
        return;
    }

    const isPractice = map.getAttribute("data-is-practice") === "true";
    const routeDataElement = document.getElementById("route-data");

    if (!routeDataElement) {
        console.error("Could not find route data.");
        //question.textContent = "Could not load the route.";
        return;
    }

    const routeData = JSON.parse(routeDataElement.textContent);
    const turns = routeData.turns;
    const totalTurns = turns.length;

    const pathCanvas = document.createElement("canvas");
    const context = pathCanvas.getContext("2d");

    pathCanvas.style.position = "absolute";
    pathCanvas.style.top = "0";
    pathCanvas.style.left = "0";
    pathCanvas.style.width = "100%";
    pathCanvas.style.height = "100%";
    pathCanvas.style.zIndex = "1";

    map.insertBefore(pathCanvas, car);
    car.style.zIndex = "2";

    pathCanvas.width = map.clientWidth;
    pathCanvas.height = map.clientHeight;

    context.strokeStyle = "#3D85C6";
    context.lineWidth = 16;
    context.lineCap = "round";
    context.lineJoin = "round";

    let pathPoints = [];

    function initializePath() {
        pathPoints = [
            routeData.start,
            ...turns.slice(0, currentTurnIndex).map(turn => ({
                x: turn.x,
                y: turn.y
            }))
        ];

        drawPath();
    }

    function drawPath(movingPoint = null) {
        context.clearRect(0, 0, pathCanvas.width, pathCanvas.height);

        const points = movingPoint
            ? [...pathPoints, movingPoint]
            : pathPoints;

        if (points.length < 2) return;

        context.beginPath();

        points.forEach(function (point, index) {
            const x = (point.x / 100) * pathCanvas.width;
            const y = (point.y / 100) * pathCanvas.height;

            if (index === 0) {
                context.moveTo(x, y);
            } else {
                context.lineTo(x, y);
            }
        });

        context.stroke();
    }

    let currentTurnIndex = parseInt(map.dataset.turnNumber, 10) - 1;
    let answerStartTime = null;
    let buttonsEnabled = false;
    let carAngle = null;


    const csrfToken = form.querySelector(
        "[name=csrfmiddlewaretoken]"
    ).value;

    const answerUrl = form.dataset.answerUrl;
    const completeUrl = form.dataset.completeUrl;

    function setCarPosition(point) {
        car.style.left = point.x + "%";
        car.style.top = point.y + "%";
    }

    function faceCarToward(from, to) {
        const dx = (to.x - from.x) * map.clientWidth / 100;
        const dy = (to.y - from.y) * map.clientHeight / 100;

        const angle =
            Math.atan2(dy, dx) * (180 / Math.PI) + 90;
        if (carAngle === null) { carAngle  = angle; }
        else{
            
            let delta = (((angle - carAngle) % 360) + 360) % 360;
            if (delta > 180) delta -= 360;
            carAngle += delta;
        }

        car.style.setProperty("--car-angle", carAngle + "deg");
    }

    function disableButtons() {
        buttonsEnabled = false;

        buttons.forEach(function (button) {
            button.disabled = true;
        });
    }

    function enableButtons() {
        if (finishing) return;

        buttonsEnabled = true;

        buttons.forEach(function (button) {
            button.disabled = false;
        });

        //question.textContent = "Which way should the car go?";
        answerStartTime = performance.now();

        say("Choose LEFT or RIGHT.");
    }

    function updateProgress() {
        map.dataset.turnNumber = turns[currentTurnIndex].number;

        if (progress) {
            progress.textContent =
                "Turn " + turns[currentTurnIndex].number +
                " of " + totalTurns;
        }

        turnIdInput.value = turns[currentTurnIndex].id;
    }

    function moveCar(from, to, duration, callback) {
        if (reducedMotion) {
            setCarPosition(to);
            pathPoints.push(to);
            drawPath();
            callback();
            return;
        }

        const startTime = performance.now();

        function animate(currentTime) {
            const elapsed = currentTime - startTime;
            const progressValue = Math.min(elapsed / duration, 1);

            const point = {
                x: from.x + (to.x - from.x) * progressValue,
                y: from.y + (to.y - from.y) * progressValue
            };

            setCarPosition(point);
            drawPath(point);

            if (progressValue < 1) {
                requestAnimationFrame(animate);
            } else {
                pathPoints.push(to);
                drawPath();
                setCarPosition(to);
                callback();
            }
        }

        requestAnimationFrame(animate);
    }

    async function finishRoute(fromPoint) {
        if (finishing) return;

        finishing = true;
        disableButtons();
        feedback.textContent = "";
        say("Finishing the route…");

        const destination = routeData.finish;

        if (
            destination &&
            Number.isFinite(destination.x) &&
            Number.isFinite(destination.y) &&
            destination.x >= 0 &&
            destination.x <= 100 &&
            destination.y >= 0 &&
            destination.y <= 100
        ) {
            faceCarToward(fromPoint, destination);

            await new Promise((resolve) => {
                moveCar(fromPoint, destination, 900, resolve);
            });
        }

        say(
            isPractice
                ? "Practice complete. Preparing your test…"
                : "Test complete. Opening your results…"
        );

        await wait(1000);
        window.location.href = completeUrl;
    }

    function moveToCurrentTurn(fromPoint) {
        if (currentTurnIndex >= totalTurns) {
            finishRoute(fromPoint);
            return;
        }

        const currentTurn = turns[currentTurnIndex];

        updateProgress();
        disableButtons();

        //question.textContent = "Watch the car...";

        const destination = {
            x: currentTurn.x,
            y: currentTurn.y
        };

        faceCarToward(fromPoint, destination);

        moveCar(fromPoint, destination, 900, function () {
            enableButtons();
        });
    }

    async function submitAnswer(selectedAnswer) {
        if (!buttonsEnabled) {
            return;
        }

        disableButtons();

        const responseTime = Math.max(
            0,
            Math.round(performance.now() - answerStartTime)
        );

        //answerInput.value = selectedAnswer;
        //latencyInput.value = responseTime;
        //question.textContent = "Recording answer...";

        try {
            const response = await fetch(answerUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify({
                    turn_id: turnIdInput.value,
                    answer: selectedAnswer,
                    latency_ms: responseTime
                })
            });

            const result = await response.json();

            console.log("Server response:", result);
            console.log(
                "Current turn index before advancing:",
                currentTurnIndex
            );

            if (!response.ok || !result.success) {
                throw new Error(
                    result.error || "Could not save your answer."
                );
            }

            if (result.completed) {
                await finishRoute(turns[currentTurnIndex]);
                return;
            }

            const previousTurn = turns[currentTurnIndex];

            currentTurnIndex++;

            console.log(
                "Current turn index after advancing:",
                currentTurnIndex
            );
            console.log("Next turn:", turns[currentTurnIndex]);

            const previousPoint = {
                x: previousTurn.x,
                y: previousTurn.y
            };

            moveToCurrentTurn(previousPoint);
        } catch (error) {
            console.error("Answer submission failed:", error);
            //question.textContent =
            //    error.message || "An error occurred. Please try again.";

            // Keep the same turn active so the patient can retry.
            enableButtons();
        }
    }

    async function submitPracticeAnswer(selectedAnswer) {
        if (!buttonsEnabled) {
            return;
        }

        const currentTurn = turns[currentTurnIndex];

        if (selectedAnswer === currentTurn.correct_answer) {
            feedback.textContent = "Correct! Next turn.";
            feedback.style.color = "green";

            disableButtons();

            const previousPoint = {
                x: currentTurn.x,
                y: currentTurn.y
            };

            currentTurnIndex++;
            moveToCurrentTurn(previousPoint);
        } else {
            feedback.textContent = "Incorrect! Try again.";
            feedback.style.color = "red";
        }
    }

    buttons.forEach(function (button) {
        button.addEventListener("click", function () {
            if (isPractice) {
                console.log("Practice: submitting practice answer");
                submitPracticeAnswer(button.dataset.answer);
            } else {
                console.log("Test: submitting test answer");
                submitAnswer(button.dataset.answer);
            }
        });
    });

    disableButtons();

    if (
        !Array.isArray(turns) ||
        currentTurnIndex < 0 ||
        currentTurnIndex >= totalTurns
    ) {
        console.error("Invalid turn data.");
        //question.textContent = "Could not load the current turn.";
        return;
    }

    // On a resumed test, start at the last answered intersection.
    // Do not replay earlier turns.
    const startingPoint = currentTurnIndex === 0
        ? routeData.start
        : {
            x: turns[currentTurnIndex - 1].x,
            y: turns[currentTurnIndex - 1].y
        };

    initializePath();
    setCarPosition(startingPoint);

    async function begin() {
        const mapImage = map.querySelector(".map-image");

        try {
            if (mapImage && !mapImage.complete) {
                await new Promise((resolve, reject) => {
                    mapImage.addEventListener("load", resolve, {
                        once: true
                    });
                    mapImage.addEventListener("error", reject, {
                        once: true
                    });
                });
            }

            if (mapImage && !mapImage.naturalWidth) {
                throw new Error("Map unavailable");
            }

            for (const count of [3, 2, 1]) {
                say(
                    (isPractice ? "Practice" : "Test") +
                    " begins in " + count + "…"
                );
                await wait(1000);
            }

            say("Watch the car…");
            moveToCurrentTurn(startingPoint);
        } catch (error) {
            say("The map could not load. Reload this page to try again.");
        }
    }

    begin();
});
