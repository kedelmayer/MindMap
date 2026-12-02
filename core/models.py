import uuid
import random
import secrets
import math

from django.db import models, transaction
from django.db.models import Avg
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core import signing
from django.utils import timezone
from django.urls import reverse
from datetime import timedelta
from statistics import mean, stdev
from django.conf import settings
from . import outliers

class Patient(models.Model):
    """Anonymous patient record owned by one provider."""

    patient_id = models.CharField(max_length=10, unique=True)
    provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="patients",
    )
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.patient_id

    @classmethod
    def create_patient(cls, provider):
        return cls.objects.create(
            patient_id=f"P-{uuid.uuid4().hex[:8].upper()}",
            provider=provider,
        )

    #def get_tests(self):
    #    return self.tests.order_by("-date_created")

    def get_average_accuracy(self):
        responses = PatientResponse.objects.filter(
            test__patient=self,
            test__status=Test.COMPLETED,
        )
        total = responses.count()
        if total == 0:
            return 0.0

        correct = responses.filter(is_correct=True).count()
        return round((correct / total) * 100, 2)

    def get_average_latency(self):
        result = PatientResponse.objects.filter(
            test__patient=self,
            test__status=Test.COMPLETED,
        ).aggregate(average=models.Avg("response_time_ms"))

        return round(result["average"] or 0, 2)

    def get_outliers(self):
        responses = list(
            PatientResponse.objects.filter(
                test__patient=self,
                test__status=Test.COMPLETED,
            ).select_related("turn")
        )
        orient = dict(Turn.ORIENTATIONS)
        types = dict(Turn.TURN_TYPES)

        dimensions = {
            "Orientation": lambda r: orient[r.car_orientation],
            "Turn type": lambda r: types[r.turn.turn_type],
        }
        return outliers.find_cumulative_outliers(responses, dimensions)

    def get_summary(self):
        return {
            "patient_id": self.patient_id,
            "average_accuracy": self.get_average_accuracy(),
            "average_latency": self.get_average_latency(),
            "number_of_tests": self.tests.count()
        }

class Route(models.Model):
    """One map and its ordered sequence of turns."""

    route_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100, blank=True)

    map_image = models.ImageField(
        upload_to="maps/"
    )


    start_x = models.PositiveIntegerField(default=0)
    start_y = models.PositiveIntegerField(default=0)

    number_of_turns = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name or self.route_id

    def get_turns(self):
        return self.turns.order_by("sequence_number")

    def sync_turn_count(self):
        self.number_of_turns = self.turns.count()
        self.save(update_fields=["number_of_turns"])

    PRACTICE_ROUTE_ID = "R-pr"
    @classmethod
    def pick_for_patient(cls, patient):
        """Automatically chooses a route. Prioritizes routes that the patient has not yet taken."""
        routes = cls.objects.filter(number_of_turns__gt=0).exclude(route_id=cls.PRACTICE_ROUTE_ID)
        pool = list(routes.exclude(tests__patient=patient)) or list(routes)
        return random.choice(pool) if pool else None

def generate_token(): return secrets.token_urlsafe(16)
def default_valid_days():
    return getattr(settings, "TEST_LINK_VALID_DAYS", 7)

class Test(models.Model):
    """One patient's attempt at one route."""

    EXPORT_HEADERS = [
        "test_id",
        "patient_id",
        "route_id",
        "date_taken",
        "date_completed",
        "turn_number",
        "turn_type",
        "car_orientation",
        "correct_answer",
        "selected_answer",
        "is_correct",
        "response_time_ms",
        "answered_at",
    ]

    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"

    STATUSES = [
        (NOT_STARTED, "Not started"),
        (IN_PROGRESS, "In progress"),
        (COMPLETED, "Completed"),
    ]

    access_token = models.CharField(
        max_length=32,
        unique=True,
        default=generate_token,
        editable=False,
    )
    expires_at = models.DateTimeField(null=True, blank=True)

    test_id = models.CharField(max_length=10, unique=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="tests",
    )
    route = models.ForeignKey(
        Route,
        on_delete=models.PROTECT,
        related_name="tests",
    )
    date_created = models.DateTimeField(auto_now_add=True)
    date_taken = models.DateTimeField(null=True, blank=True)
    date_completed = models.DateTimeField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=STATUSES,
        default=NOT_STARTED,
    )

    def __str__(self):
        return self.test_id

    def get_absolute_url(self):
            return reverse(
                    "core:start_test",
                    kwargs={"token": self.access_token}
                    )

    def is_expired(self):
        return self.expires_at is not None and timezone.now() > self.expires_at

    @classmethod
    def create_test(cls, patient, route, valid_days=None):
        if valid_days is None:
            valid_days = default_valid_days()
        return cls.objects.create(
            test_id=f"T-{uuid.uuid4().hex[:8].upper()}",
            patient=patient,
            route=route,
            expires_at=timezone.now() + timedelta(days=valid_days),
        )

    def start_test(self):
        if self.status != "NOT_STARTED":
            return False
        self.status = "IN_PROGRESS"
        self.date_taken = timezone.now()
        self.save()
        return True

    def complete_test(self):
        if self.status != self.IN_PROGRESS:
            return False

        self.status = self.COMPLETED
        self.date_completed = timezone.now()
        self.save(update_fields=["status", "date_completed"])
        return True   

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=["is_read"])

    def get_results(self):
        return self.responses.select_related("turn").order_by("turn__sequence_number")

    def get_next_turn(self):
        answered = self.responses.values_list("turn_id", flat=True)
        return self.route.get_turns().exclude(id__in=answered).first()
    def get_accuracy(self):
        qs = self.responses.all()
        total = qs.count()
        if total == 0:
            return None
        return qs.filter(is_correct=True).count() / total * 100
    def get_latency(self):
        qs = self.responses.all()
        return qs.aggregate(avg=Avg("response_time"))["avg"]

    def get_next_turn(self):
        answered_turn_ids = self.responses.values_list("turn_id", flat=True)
        return self.route.turns.exclude(id__in=answered_turn_ids).first()

    def calculate_accuracy(self):
        responses = self.responses.all()
        total = responses.count()

        if total == 0:
            return 0.0

        correct = responses.filter(is_correct=True).count()
        return round((correct / total) * 100, 2)

    def calculate_average_latency(self):
        result = self.responses.aggregate(
            average=models.Avg("response_time_ms")
        )
        return round(result["average"] or 0, 2)

    def get_export_rows(self):
        """Preparing the test's data for export ."""
        def iso(value):
            return timezone.localtime(value).isoformat() if value else ""
 
        for r in self.get_results():
            yield [
                self.test_id, self.patient.patient_id, self.route.route_id,
                iso(self.date_taken), iso(self.date_completed),
                r.turn.sequence_number, r.turn.turn_type, r.car_orientation,
                r.correct_answer, r.selected_answer, r.is_correct,
                r.response_time_ms, iso(r.timestamp),
            ]

    def get_outliers(self):
        responses = list(self.responses.select_related("turn"))
        orient = dict(Turn.ORIENTATIONS)
        types = dict(Turn.TURN_TYPES)
        sides = dict(Turn.DIRECTIONS)
        thirds = ("first third", "middle third", "last third")

        dimensions = [
            ("Orientation", lambda r, i, n: orient[r.car_orientation]),
            ("Turn type", lambda r, i, n: types[r.turn.turn_type]),
            ("Correct answer", lambda r, i, n: sides[r.correct_answer]),
            ("Position in test", lambda r, i, n: thirds[min(i * 3 // n, 2)]),
        ]
        return outliers.find_outliers(responses, dimensions)

class Turn(models.Model):
    """One decision point on a route."""

    LEFT = "LEFT"
    RIGHT = "RIGHT"

    DIRECTIONS = [
        (LEFT, "Left"),
        (RIGHT, "Right"),
    ]

    NORTH = "NORTH"
    SOUTH = "SOUTH"
    EAST = "EAST"
    WEST = "WEST"
    NORTHEAST = "NORTHEAST"
    NORTHWEST = "NORTHWEST"
    SOUTHEAST = "SOUTHEAST"
    SOUTHWEST = "SOUTHWEST"

    ORIENTATIONS = [
        (NORTH, "North"),
        (SOUTH, "South"),
        (EAST, "East"),
        (WEST, "West"),
        (NORTHEAST, "Northeast"),
        (NORTHWEST, "Northwest"),
        (SOUTHEAST, "Southeast"),
        (SOUTHWEST, "Southwest"),
    ]

    FORWARD = "FORWARD"
    LEFT_SHIFT = "LEFT_SHIFT"
    RIGHT_SHIFT = "RIGHT_SHIFT"
    INVERTED = "INVERTED"



    TURN_TYPES = [
        (FORWARD, "Forward"),
        (LEFT_SHIFT, "Left shift"),
        (RIGHT_SHIFT, "Right shift"),
        (INVERTED, "Inverted"),
    ]

    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name="turns",
    )
    sequence_number = models.PositiveIntegerField()
    turn_type = models.CharField(
        max_length=12,
        choices=TURN_TYPES,
        default=FORWARD,
    )
    correct_direction = models.CharField(
        max_length=5,
        choices=DIRECTIONS,
    )
    car_orientation = models.CharField(
        max_length=9,
        choices=ORIENTATIONS,
    )

    turn_x = models.PositiveIntegerField(default=0)
    turn_y = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sequence_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["route", "sequence_number"],
                name="unique_turn_number_per_route",
            )
        ]

    def __str__(self):
        return f"{self.route.route_id}, turn {self.sequence_number}"

    #def get_next_turn(self):
    #    return self.route.turns.filter(
    #        sequence_number__gt=self.sequence_number
    #    ).first()


class PatientResponse(models.Model):
    """The answer and response time recorded for one patient turn."""

    ANSWERS = Turn.DIRECTIONS

    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    turn = models.ForeignKey(
        Turn,
        on_delete=models.PROTECT,
        related_name="responses",
    )
    selected_answer = models.CharField(
        max_length=5,
        choices=ANSWERS,
    )
    correct_answer = models.CharField(
        max_length=5,
        choices=ANSWERS,
    )
    is_correct = models.BooleanField()
    response_time_ms = models.PositiveIntegerField()
    car_orientation = models.CharField(
        max_length=9,
        choices=Turn.ORIENTATIONS,
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["turn__sequence_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["test", "turn"],
                name="unique_response_per_test_turn",
            )
        ]

    def __str__(self):
        return f"{self.test.test_id} - turn {self.turn.sequence_number}"

    def clean(self):
        if self.turn_id and self.test_id:
            if self.turn.route_id != self.test.route_id:
                raise ValidationError(
                    "The turn does not belong to this test's route."
                )

        if self.response_time_ms is not None:
            if self.response_time_ms > 600_000:
                raise ValidationError(
                    "Response time cannot exceed ten minutes."
                )

    @classmethod
    def record_response(cls, test, turn, answer, response_time_ms):
        answer = str(answer).upper()

        if test.status != Test.IN_PROGRESS:
            raise ValidationError("The test is not currently in progress.")

        if turn.route_id != test.route_id:
            raise ValidationError("The turn does not belong to this test.")

        if answer not in {Turn.LEFT, Turn.RIGHT}:
            raise ValidationError("Answer must be LEFT or RIGHT.")

        if cls.objects.filter(test=test, turn=turn).exists():
            raise ValidationError("This turn has already been answered.")

        try:
            response_time_ms = int(round(float(response_time_ms)))
        except (TypeError, ValueError):
            raise ValidationError("Response time must be a number.")

        if response_time_ms < 0:
            raise ValidationError("Response time cannot be negative.")

        with transaction.atomic():
            response = cls(
                test=test,
                turn=turn,
                selected_answer=answer,
                correct_answer=turn.correct_direction,
                is_correct=answer == turn.correct_direction,
                response_time_ms=response_time_ms,
                car_orientation=turn.car_orientation,
            )
            response.full_clean()
            response.save()
            return response

    #def calculate_accuracy(self):
    #    return 100 if self.is_correct else 0

    #def get_latency(self):
    #    return self.response_time_ms

class Provider(models.Model):
    """A user who can create patients, administer tests, and view their test results."""

    provider_id = models.CharField(max_length=10, unique=True)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="provider_profile",
    )

    display_name = models.CharField(max_length=50, blank=True)
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name or self.provider_id

    @staticmethod
    def normalize_email(email):
        return (email or "").strip().lower()

    @classmethod
    def create_provider(cls, email, password, display_name=""):
        email = cls.normalize_email(email)

        if not email:
            raise ValidationError("An email address is required.")
        
        if User.objects.filter(username__iexact=email).exists():
            raise ValidationError("A user with this email already exists.")

        if not password:
            raise ValidationError("A password is required.")

        validate_password(password)

        with transaction.atomic():
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
            )
            provider_id=f"D-{uuid.uuid4().hex[:8].upper()}"
            return cls.objects.create(
                user=user,
                provider_id=provider_id,
                display_name=(display_name or "").strip() or provider_id,
            )

    @classmethod
    def authenticate(cls, request, email, password):
        """
        Validates the email and password through Django's auth backends.
        Returns the Provider instance if successful, or None if not.
        Logs the user in with django.contrib.auth.login(request, provider.user)
        """
        user = authenticate(
            request,
            username=cls.normalize_email(email),
            password=password
        )
        if user is None:
            return None
        return getattr(user, "provider_profile", None)

    def set_display_name(self, name):
        name = (name or "").strip()
        if not name:
            raise ValidationError("Display name cannot be empty.")
        self.display_name = name
        self.save(update_fields=["display_name"])

    def create_patient(self):
        return Patient.create_patient(provider=self.user)

    def get_patients(self):
        return self.user.patients.order_by("-date_created")

    def get_patient(self, patient_id):
        return self.user.patients.filter(patient_id=patient_id).first()

    def get_dashboard_patients(self):
        return self.get_patients().annotate(
            test_count=models.Count("tests", distinct=True),
            unread_count=models.Count(
                "tests", filter=models.Q(
                    tests__status=Test.COMPLETED,
                    tests__is_read=False
                    ),
                distinct=True
            ),
        )

    def send_test(self, patient, route=None, valid_days=None):
        if patient.provider_id != self.user.id:
            raise ValidationError("This is not your patient.")

        route = route or Route.pick_for_patient(patient)
        if route is None:
            raise ValidationError("No available routes for this patient.")

        return Test.create_test(
            patient=patient, route=route, valid_days=valid_days
    )

    def send_test_link(self, test, link, to_email):
        expires = timezone.localtime(test.expires_at).strftime("%B %d, %Y")
        send_mail(
            subject="Your Money Road Map test link",
            message=(
                "You have been sent a visuospatial test.\n\n"
                "Open this link in the browser you will use to take it:\n"
                f"{link}\n\n"
                f"The link expires on {expires}."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
        )

    @staticmethod
    def get_test_link(request, test):
        """Generates a test URL to send to the patient."""
        return request.build_absolute_uri(
            test.get_absolute_url()
        )

    def get_tests(self):
        return (
            Test.objects.filter(patient__provider=self.user)
            .select_related("patient", "route")
            .order_by("-date_created")
        )

    def get_test(self, test_id):
        return self.get_tests().filter(test_id=test_id).first()

    def get_unread_tests(self):
        return self.get_tests().filter(
            status=Test.COMPLETED,
            is_read=False
        )

    email_verified = models.BooleanField(default=False)

    VERIFY_SALT = "provider-email-verify"
    VERIFY_MAX_AGE = 60 * 60 * 24 * 3  # 3 days

    @staticmethod
    def email_in_use(email):
        return (
            User.objects.filter(username__iexact=email)
            .exclude(provider_profile__email_verified=False)
            .exists()
        )

    @staticmethod
    def _clear_unverified(email):
        User.objects.filter(
            username__iexact=email,
            provider_profile__email_verified=False,
        ).delete()

    @classmethod
    def create_provider(cls, email, password, display_name=""):
        email = cls.normalize_email(email)

        if not email:
            raise ValidationError("An email address is required.")
        if cls.email_in_use(email):
            raise ValidationError("A user with this email already exists.")
        if not password:
            raise ValidationError("A password is required.")

        validate_password(password)

        with transaction.atomic():
            cls._clear_unverified(email)
            user = User.objects.create_user(
                username=email, email=email, password=password,
            )
            provider_id = f"D-{uuid.uuid4().hex[:8].upper()}"
            return cls.objects.create(
                user=user,
                provider_id=provider_id,
                display_name=(display_name or "").strip() or provider_id,
            )

    def send_verification_email(self, request, new_email=None):
        """Verify the current email (signup) or a new one (email change)."""
        target = self.normalize_email(new_email) if new_email else self.user.email
        token = signing.dumps(
            {"provider": self.pk, "old": self.user.email, "new": target},
            salt=self.VERIFY_SALT,
        )
        link = request.build_absolute_uri(
            reverse("core:provider_verify_email", args=[token])
        )
        if settings.DEBUG:
            print(f"\n[DEV] Verification link: {link}\n")
        send_mail(
            subject="Verify your MindMap email address",
            message=(
                "Please confirm this email address for your MindMap "
                f"provider account:\n\n{link}\n\n"
                "This link expires in 3 days. If you didn't request this, "
                "you can ignore this email."
            ),
            from_email=None,  # uses DEFAULT_FROM_EMAIL
            recipient_list=[target],
        )

    @classmethod
    def verify_email(cls, token):
        try:
            data = signing.loads(
                token, salt=cls.VERIFY_SALT, max_age=cls.VERIFY_MAX_AGE
            )
        except signing.BadSignature:  # includes SignatureExpired
            raise ValidationError(
                "This verification link is invalid or has expired."
            )

        provider = (
            cls.objects.select_related("user").filter(pk=data["provider"]).first()
        )

        if provider is None or provider.user.email != data["old"]:
            raise ValidationError("This verification link is no longer valid.")

        new = data["new"]
        with transaction.atomic():
            if new != provider.user.email:
                if cls.email_in_use(new):
                    raise ValidationError(
                        "That email address is already in use."
                    )
                cls._clear_unverified(new)
                provider.user.username = new
                provider.user.email = new
                provider.user.save(update_fields=["username", "email"])
            provider.email_verified = True
            provider.save(update_fields=["email_verified"])
        return provider