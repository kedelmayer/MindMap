import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from .models import PatientResponse, Test


DEMO_TEST_ID = "T-DEMO001"
PRACTICE_TEST_ID = "T-pr"
REAL_TEST_SESSION_KEY = "pending_real_test_id"
MAP_WIDTH = 1920
MAP_HEIGHT = 1080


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


#def _timer_key(test, turn):
#    return f"test_{test.pk}_turn_{turn.pk}_started"

def _get_route_data(route):
    turns = route.get_turns()

    return {
        "start": {
            "x": (route.start_x / MAP_WIDTH) * 100,
            "y": (route.start_y / MAP_HEIGHT) * 100,
        },
        "turns": [
            {
                "id": turn.pk,
                "number": turn.sequence_number,
                "x": (turn.turn_x / MAP_WIDTH) * 100,
                "y": (turn.turn_y / MAP_HEIGHT) * 100,
                "orientation": turn.car_orientation,
                "correct_answer": turn.correct_direction,
            }
            for turn in turns
        ],
    }

def _map_context(test, current_turn, error_message=None):
    route = test.route

    return {
        "test": test,
        "route": route,
        "current_turn": current_turn,
        "turn_number": current_turn.sequence_number,
        "total_turns": route.number_of_turns,
        "error_message": error_message,
        "map_image": route.map_image.url,
        "route_data": _get_route_data(route),
        "is_practice": test.test_id == PRACTICE_TEST_ID,

    }

def _can_access(request, test_id):
    return (
        test_id in (PRACTICE_TEST_ID, DEMO_TEST_ID)
        or request.session.get(REAL_TEST_SESSION_KEY) == test_id
    )

def assessment(request, test_id):
    if not _can_access(request, test_id):
            return render(request, "core/invalid_key.html", status=400)
    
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

    return render(
        request,
        "core/assessment.html",
        _map_context(test, current_turn),
    )


@require_POST
def submit_answer(request, test_id):
    if not _can_access(request, test_id):
        return JsonResponse(
            {"success": False, "error": "Not authorized."}, status=403
        )
    
    test = get_object_or_404(
        Test.objects.select_related("route"),
        test_id=test_id,
    )

    if test.status != Test.IN_PROGRESS:
        return JsonResponse(
            {
                "success": False,
                "error": "This test is not in progress.",
            },
            status=409,
        )

    try:
        payload = json.loads(request.body)
        turn_id = payload.get("turn_id")
        answer = payload.get("answer", "")
        response_time_ms = int(payload.get("latency_ms"))
    except (json.JSONDecodeError, TypeError, ValueError):
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid answer data.",
            },
            status=400,
        )

    current_turn = test.get_next_turn()

    if current_turn is None:
        test.complete_test()
        return JsonResponse({
            "success": True,
            "completed": True,
        })

    if str(current_turn.pk) != str(turn_id):
        return JsonResponse(
            {
                "success": False,
                "error": "This is not the active turn.",
            },
            status=409,
        )

    try:
        PatientResponse.record_response(
            test=test,
            turn=current_turn,
            answer=answer,
            response_time_ms=response_time_ms,
        )
    except ValidationError as error:
        return JsonResponse(
            {
                "success": False,
                "error": error.messages[0],
            },
            status=400,
        )

    if test.get_next_turn() is None:
        test.complete_test()

        return JsonResponse(
            {
                "success": True,
                "completed": True,
            }
        )

    return JsonResponse(
        {
            "success": True,
            "completed": False,
        }
    )


def test_complete(request, test_id):
    if not _can_access(request, test_id):
        return render(request, "core/invalid_key.html", status=400)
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

def start_test(request, token):
    test = get_object_or_404(
        Test,
        access_token=token
    )

    if test.test_id == PRACTICE_TEST_ID:
        return render(request, "core/invalid_key.html", status=400)

    if test.status == Test.COMPLETED:
        return render(request, "core/already_completed.html", status=410)

    if test.status == Test.NOT_STARTED and test.is_expired():
        return render(request, "core/link_expired.html", status=410)

    request.session[REAL_TEST_SESSION_KEY] = test.test_id
    return redirect("core:practice_home")

def practice_home(request):
    real_test_id = request.session.get(REAL_TEST_SESSION_KEY)

    if not real_test_id:
        return render(
            request,
            "core/invalid_key.html",
            status=400
        )

    return render(
        request,
        "core/practice_home.html"
    )

def start_practice(request):
    if not request.session.get(REAL_TEST_SESSION_KEY):
        return render(
            request,
            "core/invalid_key.html",
            status=400
        )

    return redirect(
        "core:assessment",
        test_id=PRACTICE_TEST_ID
    )

def practice_complete(request):
    if not request.session.get(REAL_TEST_SESSION_KEY):
        return render(
            request,
            "core/invalid_key.html",
            status=400
        )

    return redirect("core:real_test_home")

def real_test_home(request):
    real_test_id = request.session.get(REAL_TEST_SESSION_KEY)

    if not real_test_id:
        return render(
            request,
            "core/invalid_key.html",
            status=400
        )

    test = get_object_or_404(
        Test,
        test_id=real_test_id
    )

    return render(
        request,
        "core/real_test_home.html",
        {"test": test}
    )

def start_real_test(request):
    real_test_id = request.session.get(REAL_TEST_SESSION_KEY)

    if not real_test_id:
        return render(
            request,
            "core/invalid_key.html",
            status=400
        )

    return redirect(
        "core:assessment",
        test_id=real_test_id
    )