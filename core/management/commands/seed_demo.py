from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Patient, Route, Test, Turn


class Command(BaseCommand):
    help = "Create/reset the Money Road Map demo data."

    def handle(self, *args, **options):

        # -------------------------------------------------
        # Provider
        # -------------------------------------------------

        provider, _ = User.objects.get_or_create(
            username="demo_provider",
            defaults={
                "email": "demo@example.com",
            },
        )


        # -------------------------------------------------
        # Route
        # -------------------------------------------------

        route, _ = Route.objects.update_or_create(
            route_id="R-DEMO01",
            defaults={
                "name": "Money Road Map Demo Route",

                # These files live under MEDIA_ROOT.
                "map_image": "maps/demo_map.png",
                "path_image": "routes/demo_route.png",
                "start_x": 49,
                "start_y": 416,

                "number_of_turns": 5,
            },
        )


        # -------------------------------------------------
        # Turns
        # -------------------------------------------------

        turns = [
            # I accidently created the initial coordinates in a 1920x1080 space, but the map image I'm using is 870x586. Hence the ugly math.
            (1, Turn.LEFT, Turn.EAST, 49*1920/870, 495*1080/586),
            (2, Turn.LEFT, Turn.NORTH, 271*1920/870, 495*1080/586),
            (3, Turn.RIGHT, Turn.EAST, 271*1920/870, 418*1080/586),
            (4, Turn.LEFT, Turn.NORTH, 376*1920/870, 418*1080/586),
            (5, Turn.LEFT, Turn.WEST, 376*1920/870, 338*1080/586),
            (6, Turn.RIGHT, Turn.NORTH, 271*1920/870, 338*1080/586),
            (7, Turn.LEFT, Turn.WEST, 271*1920/870, 178*1080/586),
            (8, Turn.LEFT, Turn.SOUTH, 153*1920/870, 178*1080/586),
            (9, Turn.RIGHT, Turn.WEST, 153*1920/870, 252*1080/586),
            (10, Turn.RIGHT, Turn.NORTH, 36*1920/870, 252*1080/586),
            (11, Turn.RIGHT, Turn.EAST, 36*1920/870, 30*1080/586),
            (12, Turn.RIGHT, Turn.SOUTH, 501*1920/870, 30*1080/586),
            (13, Turn.RIGHT, Turn.WEST, 501*1920/870, 100*1080/586),
            (14, Turn.LEFT, Turn.SOUTH, 384*1920/870, 100*1080/586),
            (15, Turn.LEFT, Turn.EAST, 384*1920/870, 177*1080/586),
            (16, Turn.RIGHT, Turn.SOUTH, 499*1920/870, 177*1080/586),
            (17, Turn.LEFT, Turn.EAST, 499*1920/870, 327*1080/586),
            (18, Turn.LEFT, Turn.NORTH, 826*1920/870, 327*1080/586),
            (19, Turn.LEFT, Turn.WEST, 826*1920/870, 185*1080/586),
            (20, Turn.LEFT, Turn.SOUTH, 720*1920/870, 185*1080/586),
            (21, Turn.RIGHT, Turn.WEST, 720*1920/870, 258*1080/586),
            (22, Turn.RIGHT, Turn.NORTH, 610*1920/870, 258*1080/586),
            (23, Turn.RIGHT, Turn.EAST, 610*1920/870, 92*1080/586),
            (24, Turn.RIGHT, Turn.SOUTH, 826*1920/870, 92*1080/586),
        ]

        for number, answer, orientation, x, y in turns:

            Turn.objects.update_or_create(
                route=route,
                sequence_number=number,
                defaults={
                    "turn_type": Turn.FORWARD,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )


        # Make sure number_of_turns matches
        # the actual number of Turn records.

        route.sync_turn_count()


        # -------------------------------------------------
        # Patient
        # -------------------------------------------------

        patient, _ = Patient.objects.update_or_create(
            patient_id="P-DEMO001",
            defaults={
                "provider": provider,
            },
        )


        # -------------------------------------------------
        # Test
        # -------------------------------------------------

        Test.objects.filter(
            test_id="T-DEMO001"
        ).delete()

        Test.objects.create(
            test_id="T-DEMO001",
            patient=patient,
            route=route,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Demo ready. "
                "Open /start-demo/ to begin T-DEMO001."
            )
        )