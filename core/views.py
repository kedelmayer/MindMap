import time

from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from .models import PatientResponse, Test


DEMO_TEST_ID = "T-DEMO001"


def home(request):
    return render(request, "core/home.html")


def start_demo(request):
    test = Test.objects.filter(test_id=DEMO_TEST_ID).first()

    if test is None:
        return render(
            request,
            "core/setup_required.html",
            status=503,
        )

    return redirect(
        "core:assessment",
        test_id=test.test_id,
    )


def _timer_key(test, turn):
    return f"test_{test.pk}_turn_{turn.pk}_started"


def _map_context(test, current_turn=None, error_message=""):
    turns = list(test.route.get_turns())
    total_turns = len(turns)
    completed_count = test.responses.count()
    start_x, start_y = test.route.get_start_coordinates()

    if current_turn is None and completed_count < total_turns:
        current_turn = test.get_next_turn()

    visible_turns = turns[:completed_count]

    if current_turn is not None:
        visible_turns = turns[:current_turn.sequence_number]

    route_points = [(start_x, start_y)] + [
        (turn.x_coordinate, turn.y_coordinate)
        for turn in visible_turns
    ]

    if current_turn is not None:
        current_x = current_turn.x_coordinate
        current_y = current_turn.y_coordinate
        turn_number = current_turn.sequence_number
    elif turns:
        current_x = turns[-1].x_coordinate
        current_y = turns[-1].y_coordinate
        turn_number = total_turns
    else:
        current_x, current_y = start_x, start_y
        turn_number = 0

    if total_turns:
        progress_percent = round(
            (completed_count / total_turns) * 100
        )
    else:
        progress_percent = 0

    return {
        "test": test,
        "current_turn": current_turn,
        "current_x": current_x,
        "current_y": current_y,
        "route_points": " ".join(
            f"{x},{y}" for x, y in route_points
        ),
        "turn_number": turn_number,
        "total_turns": total_turns,
        "completed_count": completed_count,
        "progress_percent": progress_percent,
        "error_message": error_message,
    }


def assessment(request, test_id):
    test = get_object_or_404(
        Test.objects.select_related("patient", "route"),
        test_id=test_id,
    )

    if test.status == Test.COMPLETED:
        return redirect(
            "core:test_complete",
            test_id=test.test_id,
        )

    if test.status == Test.NOT_STARTED:
        test.start_test()

    current_turn = test.get_next_turn()

    if current_turn is None:
        test.complete_test()
        return redirect(
            "core:test_complete",
            test_id=test.test_id,
        )

    timer_key = _timer_key(test, current_turn)

    if request.method == "POST":
        posted_turn_id = request.POST.get("turn_id")
        answer = request.POST.get("answer", "")

        if posted_turn_id != str(current_turn.pk):
            context = _map_context(
                test,
                current_turn,
                "That turn is no longer active. "
                "Please answer the turn shown.",
            )
            request.session[timer_key] = time.time()

            return render(
                request,
                "core/assessment.html",
                context,
                status=409,
            )

        started_at = request.session.pop(timer_key, None)

        if started_at is None:
            try:
                response_time_ms = int(
                    request.POST.get("latency_ms", 0)
                )
            except (TypeError, ValueError):
                response_time_ms = 0
        else:
            response_time_ms = max(
                0,
                int(
                    (time.time() - float(started_at))
                    * 1000
                ),
            )

        try:
            PatientResponse.record_response(
                test=test,
                turn=current_turn,
                answer=answer,
                response_time_ms=response_time_ms,
            )
        except ValidationError as error:
            context = _map_context(
                test,
                current_turn,
                error.messages[0],
            )
            request.session[timer_key] = time.time()

            return render(
                request,
                "core/assessment.html",
                context,
                status=400,
            )

        if test.get_next_turn() is None:
            test.complete_test()

            return redirect(
                "core:test_complete",
                test_id=test.test_id,
            )

        return redirect(
            "core:assessment",
            test_id=test.test_id,
        )

    request.session[timer_key] = time.time()

    return render(
        request,
        "core/assessment.html",
        _map_context(test, current_turn),
    )


def test_complete(request, test_id):
    test = get_object_or_404(
        Test.objects.select_related("patient", "route"),
        test_id=test_id,
    )

    if test.status != Test.COMPLETED:
        return redirect(
            "core:assessment",
            test_id=test.test_id,
        )

    return render(
        request,
        "core/test_complete.html",
        {
            "test": test,
            "responses": test.get_results(),
            "accuracy": test.calculate_accuracy(),
            "average_latency": (
                test.calculate_average_latency()
            ),
        },
    )
