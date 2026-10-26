<<<<<<< HEAD
from xml.dom import ValidationErr

from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import json
from django.views.decorators.http import require_POST
from .models import Patient, PatientResponse, Route, Test, Turn

#
# PATIENT TEST VIEW
#      Pages:
#       - tests/test: The actual test page
#       - tests/patient_results: Results page for after test compelte
#

def build_turn_data(test):
    map_data = test.route.map_data()
    points = map_data.get("points", {})
    answered = set(test.responses.values_list("turn_id", flat=True))

    turns = [
        {
            "id": t.id,
            "sequence": t.sequence_number,
            "orientation": t.car_orientation,
            "point": points.get(str(t.sequence_number)),
            "answered": t.id in answered
        }
        for t in test.route.get_turns()
    ]

    return map_data.get("image"), turns

def patient_test_view(request, token):
    test = get_object_or_404(Test, access_token=token)
 
    if test.status == "COMPLETED":
        # No Retries, go right to results
        return render(request, "tests/patient_results.html")
 
    if test.status == "NOT_STARTED":
        test.start_test()
 
    map_image, turns = build_turn_data(test)
    if not turns:
        raise Http404("This test has no turns.")
 
    return render(request, "tests/test.html", {
        "test": test,
        "map_image": map_image,
        "turns": turns,
    })
 
 
@require_POST
def patient_submit_response(request, token):
    test = get_object_or_404(Test, access_token=token)
 
    try:
        body = json.loads(request.body)
        turn = get_object_or_404(Turn, id=body["turn_id"])
        response = PatientResponse.record_response(
            test,
            turn,
            body["answer"],
            float(body["response_time"]),
        )
    except (KeyError, TypeError, ValueError, ValidationErr) as e:
        # ValueError also covers bad JSON (JSONDecodeError) and bad floats.
        return JsonResponse({"error": str(e)}, status=400)
 
    test.refresh_from_db()
    return JsonResponse({
        "is_correct": response.is_correct,
        "completed": test.status == "COMPLETED",
    })
=======
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from .models import PatientResponse, Test


DEMO_TEST_ID = "T-DEMO001"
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
        "path_image": route.path_image.url,
        "route_data": _get_route_data(route),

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

    return render(
        request,
        "core/assessment.html",
        _map_context(test, current_turn),
    )


@require_POST
def submit_answer(request, test_id):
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
>>>>>>> origin/demo-test
