from django.db import models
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

    #TODO:
    #def get_average_accuracy(self):
    #def get_average_latency(self):

    def get_summary(self):
        tests = self.get_tests()
        return {
            "patient_id": self.patient_id,
            #"average_accuracy": self.get_average_accuracy(),
            #"average_latency": self.get_average_latency(),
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
            return false

        self.status = "IN_PROGRESS"
        self.date_taken = timezone.now()
        test.save()
        return True

    def complete_test(self):
        if self.status != "IN_PROGRESS":
            return false
        self.status = "COMPLETED"
        test.save()
        return True

    def mark_as_read(self):
        self.is_read = True
        self.save()

    #TODO: Methods to implement (when able):
    #get_results
    #get_accuracy
    #get_latency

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
        return 0
        # I ain't doing allat rn
        # TODO: Input validation, record & return response
    
    def calculate_accuracy(self):
        return int(self.is_correct)
    
    def get_latency(self):
        return self.response_time

    def get_orientation(self):
        return self.car_orientation
