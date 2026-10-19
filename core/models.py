from django.db import IntegrityError, models, transaction
from django.db.models import Avg
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
import uuid

class Patient(models.Model):
    patient_id = models.CharField(max_length = 10, unique = True)
    provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="patients"
    )
    date_created = models.DateTimeField(auto_now_add = True)

    def __str__(self):
        return self.patient_id

    @classmethod
    def create_patient(cls, provider):
        patient_id = f"P-{uuid.uuid4().hex[:8].upper()}"
        patient = cls(
            patient_id = patient_id,
            provider = provider
        )
        patient.save()
        return patient

    def get_tests(self):
        return self.tests.all()

    def get_average_accuracy(self):
        qs = PatientResponse.objects.filter(test_patient=self)
        total = qs.count
        if total == 0:
            return None
        return qs.filter(is_correct=True).count() / total * 100
    
    def get_average_latency(self):
        return PatientResponse.objects.foilter(test__patient=self).aggregate(avg=Avg("responce_time"))["avg"]

    def get_summary(self):
        tests = self.get_tests()
        return {
            "patient_id": self.patient_id,
            "average_accuracy": self.get_average_accuracy(),
            "average_latency": self.get_average_latency(),
            "number_of_tests": tests.count()
        }

class Test(models.Model):
    STATUSES = [
        ("NOT_STARTED", "Not started"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ]

    test_id = models.CharField(max_length = 10, unique = True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="tests"
    )

    route = models.ForeignKey(
        "Route",
        on_delete = models.PROTECT,
        related_name = "tests"
    )
    date_created = models.functions.Now()
    date_taken = models.DateTimeField(null = True, blank = True)
    is_read = models.BooleanField(default = False)
    status = models.CharField(
        max_length = 20,
        choices = STATUSES,
        default = "NOT_STARTED"
    )

    def __str__(self):
        return self.test_id

    @classmethod
    def create_test(cls, patient, route):
        test_id = f"T-{uuid.uuid4().hex[:8].upper()}"
        test = cls(
            test_id = test_id,
            patient = patient,
            route = route,
            status = "NOT_STARTED",
            is_read = False
        )
        test.save()
        return test

    def start_test(self):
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
        return True

    def mark_as_read(self):
        self.is_read = True
        self.save()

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
        )

class Turn(models.Model):
    DIRECTION = [
        ("LEFT", "Left"),
        ("RIGHT", "Right"),
    ]
    ORIENTATION = [
        ("NORTH", "North"),
        ("SOUTH", "South"),
        ("EAST", "East"),
        ("WEST", "West"),
    ]

    route = models.ForeignKey(
        Route,
        on_delete = models.CASCADE,
        related_name = "turns",
    )

    sequence_number = models.PositiveIntegerField()
    correct_direction = models.CharField(
        max_length = 5,
        choices = DIRECTION
        )
    car_orientation = models.CharField(
        max_length = 5,
        choices = ORIENTATION
        )

    class Meta:
        ordering = ["sequence_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["route", "sequence_number"],
                name="unique_turn_number_per_route"
            )
        ]

    def __str__(self):
        return f"{self.route.route_id}, Turn {self.sequence_number}"

    def get_correct_answer(self):
        return self.correct_direction

    def get_orientation(self):
        return self.car_orientation

    def get_next_turn(self):
        return self.route.turns.filter(
            sequence_number__gt = self.sequence_number
        ).order_by("sequence_number").first()

class PatientResponse(models.Model):
    ANSWERS = [
        ("LEFT", "Left"),
        ("RIGHT", "Right"),
    ]
    
    test = models.ForeignKey(
        "Test",
        on_delete = models.CASCADE,
        related_name = "responses"
    )

    turn = models.ForeignKey(
        Turn,
        on_delete = models.PROTECT,
        related_name = "responses"
    )

    selected_answer = models.CharField(
        max_length = 5,
        choices = ANSWERS
    )

    correct_answer = models.CharField(max_length = 5)
    is_correct = models.BooleanField()
    response_time = models.FloatField()
    car_orientation = models.CharField(max_length = 5)
    timestamp = models.DateTimeField(auto_now_add = True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields = ["test", "turn"],
                name = "unique_response_per_test_turn"
            )
        ]

    def __str__(self):
        return f"{self.test.test_id} - Turn {self.turn.sequence_number}"

    @classmethod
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

    def get_orientation(self):
        return self.car_orientation
