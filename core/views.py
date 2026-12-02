import csv
import json
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import Http404, JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.views import (PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView,)


from .forms import DisplayNameForm, EmailChangeForm, ProviderLoginForm, ProviderSignupForm, ResendVerificationForm
from .models import PatientResponse, Provider, Route, Test
from .route_finishes import get_route_finish



PRACTICE_TEST_ID = "T-pr"
REAL_TEST_SESSION_KEY = "pending_real_test_id"
MAP_WIDTH = 1920
MAP_HEIGHT = 1080


def home(request):
    return render(request, "core/home.html")


#def _timer_key(test, turn):
#    return f"test_{test.pk}_turn_{turn.pk}_started"

def _get_route_data(route):
    turns = route.get_turns()

    return {
        "finish": get_route_finish(route, turns),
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
        test_id in (PRACTICE_TEST_ID, PRACTICE_TEST_ID)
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
        return redirect("core:test_complete", test_id=test.test_id)

    if test.status == Test.NOT_STARTED:
        test.start_test()

    current_turn = test.get_next_turn()

    if current_turn is None:
        test.complete_test()
        return redirect("core:test_complete", test_id=test.test_id)

    return render(
        request,
        "core/assessment.html",
        _map_context(test, current_turn),
    )

def patient_test_view(request, token):
    test = get_object_or_404(Test, access_token=token)
 
    if test.status == "COMPLETED":
        # No Retries, go right to results
        return render(request, "tests/patient_results.html")
 
    if test.status == "NOT_STARTED":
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

    if test.status == test.COMPLETED:
        return render(request, "core/link_used.html", status=410)

    if test.status == test.NOT_STARTED and test.is_expired():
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
    practice = get_object_or_404(Test, test_id=PRACTICE_TEST_ID)
    practice.responses.all().delete()
    practice.status = Test.NOT_STARTED
    practice.date_taken = None
    practice.date_completed = None
    practice.save(update_fields=["status", "date_taken", "date_completed"])

    return redirect(
        "core:assessment",
        test_id=PRACTICE_TEST_ID
    )
    #BUG: Two patients taking the practice test simultaneously would reset each other's progress.
    # I don't want to fix this right now, but if you're reading this during sprint 3 plz let me know bc I def fogot about it -Josh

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

def provider_required(view):
    """User must be logged in and have a Provider profile."""
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        provider = getattr(request.user, "provider_profile", None)
        if provider is None or not provider.email_verified:
            logout(request)
            return redirect("core:provider_login")
        request.provider = provider
        return view(request, *args, **kwargs)
    return wrapper
 
 
def provider_signup(request):
    if request.user.is_authenticated:
        return redirect("core:provider_dashboard")
 
    form = ProviderSignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        provider = form.save()
        messages.success(
            request,
            f"Account created! We sent a verification link to "
            f"{provider.user.email}. Click it to activate your account.",
        )
        return redirect("core:provider_login")

    return render(request, "core/provider_signup.html", {"form": form})
 
 
def provider_login(request):
    form = ProviderLoginForm(request.POST or None)
 
    if request.method == "POST" and form.is_valid():
        provider = Provider.authenticate(
            request,
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password"],
        )
        if provider is not None:
            if not provider.email_verified:
                form.add_error(
                    None,
                    "Please verify your email first. Check your inbox, or "
                    "request a new link below.",
                )
            else:
                login(request, provider.user)
                return redirect(request.GET.get("next") or "core:provider_dashboard")
        else:
            form.add_error(None, "Invalid email or password.")
    return render(request, "core/provider_login.html", {"form": form})
 
 
@require_POST
def provider_logout(request):
    logout(request)
    return redirect("core:provider_login")
 
 
@provider_required
def provider_dashboard(request):
    provider = request.provider
    patients = provider.get_dashboard_patients()
    query = request.GET.get("q", "").strip()
    if query:
        patients = patients.filter(patient_id__icontains = query)
    return render(request, "core/provider_dashboard.html", {
        "provider": provider,
        "patients": patients,
        "query": query,
        "unread_count": provider.get_unread_tests().count(),
    })
 
 
@provider_required
def provider_settings(request):
    provider = request.provider
    name_form = DisplayNameForm(initial={"display_name": provider.display_name})
    email_form = EmailChangeForm(request.user)

    if request.method == "POST":
        if "change_email" in request.POST:
            email_form = EmailChangeForm(request.user, request.POST)
            if email_form.is_valid():
                new_email = email_form.cleaned_data["new_email"]
                provider.send_verification_email(request, new_email)
                messages.success(
                    request,
                    f"We sent a verification link to {new_email}. Your email "
                    "won't change until you click it.",
                )
                return redirect("core:provider_settings")
        else:
            name_form = DisplayNameForm(request.POST)
            if name_form.is_valid():
                provider.set_display_name(name_form.cleaned_data["display_name"])
                messages.success(request, "Display name updated.")
                return redirect("core:provider_dashboard")

    return render(request, "core/provider_settings.html", {
        "name_form": name_form,
        "email_form": email_form,
    })
 
 
@provider_required
@require_POST
def provider_create_patient(request):
    patient = request.provider.create_patient()
    return redirect("core:provider_dashboard")

@provider_required
@require_POST
def provider_remove_patient(request, patient_id):
    patient = request.provider.get_patient(patient_id)

    if patient:
        patient.delete()

    return redirect("core:provider_dashboard")
  
 
@provider_required
def patient_profile(request, patient_id):
    provider = request.provider
    patient = provider.get_patient(patient_id)
    if patient is None:
        raise Http404
 
    tests = patient.tests.select_related("route").order_by("-date_created")
    return render(request, "core/patient_profile.html", {
        "patient": patient,
        "average_accuracy": patient.get_average_accuracy(),
        "average_latency_ms": patient.get_average_latency(),
        "outliers": patient.get_outliers(),
        "expiry_choices": settings.TEST_LINK_EXPIRY_CHOICES,
        "default_days": settings.TEST_LINK_VALID_DAYS,
        "test_rows": [
            {
                "test_id": t.test_id,
                "completed": (True if t.status == Test.COMPLETED else False),
                "status": ("Completed" if t.status == Test.COMPLETED else 
                           "Not started" if t.status == Test.NOT_STARTED else "In progress"),
                "date_created": t.date_created,
                "date_completed": t.date_completed,
                "avg_accuracy": t.calculate_accuracy,
                "avg_latency": t.calculate_average_latency,
                # only untaken tests need a link to send
                "link": (
                    provider.get_test_link(request, t)
                    if t.status == Test.NOT_STARTED else None
                ),
            }
            for t in tests
        ],
    })
 
@provider_required
@require_POST
def provider_send_test(request, patient_id):
    provider = request.provider
    patient = provider.get_patient(patient_id)
    if patient is None:
        raise Http404
 
    try:
        test = provider.send_test(patient)  # route chosen automatically
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(
            request,
            f"Test {test.test_id} created. Link: "
            f"{provider.get_test_link(request, test)}",
        )
    return redirect("core:patient_profile", patient_id=patient)

@provider_required
def provider_test_review(request, test_id):
    # Only allow the provider to review their own patient's test.
    test = get_object_or_404(
        Test.objects.select_related("patient", "route"),
        test_id=test_id,
        patient__provider=request.user,
    )

    completed = test.status == Test.COMPLETED
    test.mark_as_read()

    responses = list(test.get_results())

    # Initialize all 16 turn types.
    turn_metrics = {}

    orientations = [
        "North",
        "Northeast",
        "East",
        "Southeast",
        "South",
        "Southwest",
        "West",
        "Northwest",
    ]

    for orientation in orientations:
        for direction in ["Left", "Right"]:
            turn_type = f"{orientation} {direction}"

            turn_metrics[turn_type] = {
                "total": 0,
                "correct": 0,
                "incorrect": 0,
                "total_latency": 0,
                "accuracy": None,
                "average_latency": None,
            }

    # Normalize orientation values.
    orientation_names = {
        "N": "North",
        "NE": "Northeast",
        "E": "East",
        "SE": "Southeast",
        "S": "South",
        "SW": "Southwest",
        "W": "West",
        "NW": "Northwest",
        "NORTH": "North",
        "NORTHEAST": "Northeast",
        "EAST": "East",
        "SOUTHEAST": "Southeast",
        "SOUTH": "South",
        "SOUTHWEST": "Southwest",
        "WEST": "West",
        "NORTHWEST": "Northwest",
    }

    # Normalize turn direction values.
    direction_names = {
        "L": "Left",
        "R": "Right",
        "LEFT": "Left",
        "RIGHT": "Right",
    }

    # Group responses by orientation and correct turn direction.
    for response in responses:
        orientation = orientation_names.get(
            str(response.car_orientation)
            .strip()
            .upper()
            .replace("-", "")
            .replace(" ", "")
        )

        direction = direction_names.get(
            str(response.correct_answer).strip().upper()
        )

        turn_type = f"{orientation} {direction}"

        if turn_type not in turn_metrics:
            continue

        metrics = turn_metrics[turn_type]

        metrics["total"] += 1
        metrics["total_latency"] += response.response_time_ms

        if response.is_correct:
            metrics["correct"] += 1
        else:
            metrics["incorrect"] += 1

    # Calculate accuracy and average response time.
    for metrics in turn_metrics.values():
        if metrics["total"] > 0:
            metrics["accuracy"] = (
                metrics["correct"] / metrics["total"] * 100
            )

            metrics["average_latency"] = (
                metrics["total_latency"] / metrics["total"]
            )

    return render(
        request,
        "core/provider_test_review.html",        
        {
            "test": test,
            "patient": test.patient,
            "route": test.route,
            "responses": responses,
            "completed": completed,
            "accuracy": (
                test.calculate_accuracy() if completed else None
            ),
            "average_latency": (
                test.calculate_average_latency()
                if completed else None
            ),
            "turn_metrics": turn_metrics,
        },
    )
@provider_required
def provider_export_results(request, test_id):
    test = get_object_or_404(
        Test.objects.select_related("patient", "route"),
        test_id=test_id,
        patient__provider=request.user,
    )

    if test.status != Test.COMPLETED:
        messages.error(
            request,
            "Results can only be downloaded after the test is completed.",
        )
        return redirect(
            "core:provider_test_review",
            test_id=test.test_id,
        )

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = (
        f'attachment; filename="test-results-{test.pk}.csv"'
    )
    response["Cache-Control"] = "private, no-store"

    response.write("\ufeff")
    writer = csv.writer(response)

    writer.writerow(
        Test.EXPORT_HEADERS
        + ["accuracy_percent", "average_response_time_ms"]
    )

    accuracy = test.calculate_accuracy()
    average_latency = test.calculate_average_latency()

    def safe_cell(value):
        if isinstance(value, str) and value.lstrip().startswith(
            ("=", "+", "-", "@")
        ):
            return "'" + value
        return value

    for row in test.get_export_rows():
        writer.writerow(
            [safe_cell(value) for value in row]
            + [accuracy, average_latency]
        )

    return response


def _json_error(message, status=400):
    return JsonResponse({"success": False, "error": message}, status=status)


@login_required
@require_POST
def create_test_link(request, patient_id):
    provider = getattr(request.user, "provider_profile", None)
    if provider is None:
        return _json_error("This account is not a provider.", 403)

    patient = provider.get_patient(patient_id)
    if patient is None:
        raise Http404

    raw_days = request.POST.get("valid_days") or settings.TEST_LINK_VALID_DAYS
    try:
        valid_days = int(raw_days)
    except (TypeError, ValueError):
        return _json_error("Invalid expiration.")
    if valid_days not in settings.TEST_LINK_EXPIRY_CHOICES:
        return _json_error("Invalid expiration.")

    email = request.POST.get("email", "").strip()
    if email:
        try:
            validate_email(email)
        except ValidationError:
            return _json_error("Enter a valid email address.")

    try:
        test = provider.send_test(patient, valid_days=valid_days)
    except ValidationError as error:
        return _json_error(error.messages[0])

    link = Provider.get_test_link(request, test)

    emailed = False
    if email:
        try:
            provider.send_test_link(test, link, email)
            emailed = True
        except Exception:
            emailed = False

    return JsonResponse({
        "success": True,
        "link": link,
        "test_id": test.test_id,
        "expires_at": test.expires_at.isoformat(),
        "emailed": emailed,
    })

def provider_verify_email(request, token):
    try:
        Provider.verify_email(token)
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(request, "Your email address has been verified.")
    if request.user.is_authenticated:
        return redirect("core:provider_settings")
    return redirect("core:provider_login")


def provider_resend_verification(request):
    form = ResendVerificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = Provider.normalize_email(form.cleaned_data["email"])
        provider = (
            Provider.objects.select_related("user")
            .filter(user__username__iexact=email, email_verified=False)
            .first()
        )
        if provider:
            provider.send_verification_email(request)
        # Same message either way so emails can't be probed.
        messages.success(
            request,
            "If that address has an unverified account, we've sent a new link.",
        )
        return redirect("core:provider_login")
    return render(request, "core/provider_resend.html", {"form": form})