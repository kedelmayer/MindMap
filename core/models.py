<<<<<<< HEAD
from django.db import IntegrityError, models, transaction
from django.db.models import Avg
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
=======
>>>>>>> origin/demo-test
import uuid

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone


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
<<<<<<< HEAD
        qs = PatientResponse.objects.filter(test_patient=self)
        total = qs.count
        if total == 0:
            return None
        return qs.filter(is_correct=True).count() / total * 100
    
    def get_average_latency(self):
        return PatientResponse.objects.foilter(test__patient=self).aggregate(avg=Avg("responce_time"))["avg"]
=======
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
>>>>>>> origin/demo-test

    def get_summary(self):
        return {
            "patient_id": self.patient_id,
            "average_accuracy": self.get_average_accuracy(),
<<<<<<< HEAD
            "average_latency": self.get_average_latency(),
            "number_of_tests": tests.count()
=======
            "average_latency_ms": self.get_average_latency(),
            "number_of_tests": self.tests.count(),
>>>>>>> origin/demo-test
        }

class Route(models.Model):
    """One map and its ordered sequence of turns."""

    route_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100, blank=True)

    map_image = models.ImageField(
        upload_to="maps/"
    )

    path_image = models.ImageField(
        upload_to="routes/"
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

class Test(models.Model):
    """One patient's attempt at one route."""

    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"

    STATUSES = [
        (NOT_STARTED, "Not started"),
        (IN_PROGRESS, "In progress"),
        (COMPLETED, "Completed"),
    ]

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

    @classmethod
    def create_test(cls, patient, route):
        return cls.objects.create(
            test_id=f"T-{uuid.uuid4().hex[:8].upper()}",
            patient=patient,
            route=route,
        )

    def start_test(self):
<<<<<<< HEAD
        if self.status != "NOT_STARTED":
            return False
        self.status = "IN_PROGRESS"
        self.date_taken = timezone.now()
        self.save()
        return True

    def complete_test(self):
        if self.status != "IN_PROGRESS":
            return False
        self.status = "COMPLETED"
        self.save()
=======
        if self.status != self.NOT_STARTED:
            return False

        self.status = self.IN_PROGRESS
        self.date_taken = timezone.now()
        self.save(update_fields=["status", "date_taken"])
        return True

    def complete_test(self):
        if self.status != self.IN_PROGRESS:
            return False

        self.status = self.COMPLETED
        self.date_completed = timezone.now()
        self.save(update_fields=["status", "date_completed"])
>>>>>>> origin/demo-test
        return True

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=["is_read"])

    def get_results(self):
<<<<<<< HEAD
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

class Route(models.Model):
    route_id = models.CharField(max_length = 10, unique = True)
    map_data = models.JSONField(default = dict, blank = True)
    number_of_turns = models.PositiveIntegerField(default = 0)

    def __str__(self):
        return self.route_id
    
    def get_turns(self):
        return self.turns.order_by("sequence_number")

    def get_turn(self, sequence_number):
        return self.turns.filter(sequence_number = sequence_number).first()

    def validate_route(self):
        # Making sure that the turns in the route are in order and the directions and orientations
        # are valid. TODO: Check that the orientation stays consistent with the turn direction over
        # a route...but I don't wanna.
        turns = list(self.get_turns())

        if not turns:
            return False

        expected_numbers = list(range(1, len(turns) + 1))
        actual_numbers = [turn.sequence_number for turn in turns]

        if expected_numbers != actual_numbers:
            return False

        return all(
            turn.correct_direction in ["LEFT", "RIGHT"]
            and turn.car_orientation in [
                "NORTH", "SOUTH", "EAST", "WEST"
            ]
            for turn in turns
=======
        return self.responses.select_related("turn").order_by(
            "turn__sequence_number"
>>>>>>> origin/demo-test
        )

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

    ORIENTATIONS = [
        (NORTH, "North"),
        (SOUTH, "South"),
        (EAST, "East"),
        (WEST, "West"),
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
        max_length=5,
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
        max_length=5,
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
<<<<<<< HEAD
    def record_response(cls, test, turn, answer, response_time):
        # In case the test doesn't start for some reason
        if test.status != "IN_PROGRESS": 
            raise ValidationError("Test is not in progress.")

        # In case test routes don't match
        if turn.route_id != test.route_id:
            raise ValidationError("Turn does not belong to this test's route.")

        #If somehow the button doesn't send the correct signal
        if answer not in ("LEFT", "RIGHT"):
            raise ValidationError("Answer must be LEFT or RIGHT.")

        # If Patient is a Time Traveler
        if response_time < 0:
            raise ValidationError("Invalid response time.")
        if cls.objects.filter(test=test, turn=turn).exists():
            raise ValidationError("This turn was already answered.")
 
        try:
            with transaction.atomic(): # Send it all or nuke it
                correct = turn.get_correct_answer()
                response = cls.objects.create(
                    test=test,
                    turn=turn,
                    selected_answer=answer,
                    correct_answer=correct,
                    is_correct=(answer == correct),
                    response_time=response_time,
                    car_orientation=turn.get_orientation(),
                )
                if test.get_next_turn() is None:
                    test.complete_test()
        except IntegrityError:
            # Double-submit slipped past the .exists() check; the DB constraint caught it.
            raise ValidationError("This turn was already answered.")
        return response
    
    def calculate_accuracy(self):
        return int(self.is_correct)
    
    def get_latency(self):
        return self.response_time
=======
    def record_response(cls, test, turn, answer, response_time_ms):
        answer = str(answer).upper()
>>>>>>> origin/demo-test

        if test.status != Test.IN_PROGRESS:
            raise ValidationError(
                "The test is not currently in progress."
            )

        if turn.route_id != test.route_id:
            raise ValidationError(
                "The turn does not belong to this test."
            )

        if answer not in {Turn.LEFT, Turn.RIGHT}:
            raise ValidationError(
                "Answer must be LEFT or RIGHT."
            )

        if cls.objects.filter(test=test, turn=turn).exists():
            raise ValidationError(
                "This turn has already been answered."
            )

        try:
            response_time_ms = int(round(float(response_time_ms)))
        except (TypeError, ValueError):
            raise ValidationError(
                "Response time must be a number."
            )

        if response_time_ms < 0:
            raise ValidationError(
                "Response time cannot be negative."
            )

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
