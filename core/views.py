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
