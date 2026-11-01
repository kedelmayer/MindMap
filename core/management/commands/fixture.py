from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Patient, Route, Test, Turn


class Command(BaseCommand):
    help = "Create/reset data."

    def handle(self, *args, **options):

        # -------------------------------------------------
        # Provider-1
        # -------------------------------------------------

        provider_1, _ = User.objects.get_or_create(
            username="Provider-1",
            defaults={
                "email": "provider1@example.com",
            },
        )


        # -------------------------------------------------
        # Route-1
        # -------------------------------------------------

        route_1, _ = Route.objects.update_or_create(
            route_id="R-1",
            defaults={
                "name": "Route 1",

                # These files live under MEDIA_ROOT.
                "map_image": "maps/map1.png",
                "start_x": 146,
                "start_y": 877,

                "number_of_turns": 24,
            },
        )


        # -------------------------------------------------
        # Route-1 Turns
        # -------------------------------------------------

        #coordinates for 1980x1080 map
        turns_1 = [
            (1, Turn.INVERTED, Turn.LEFT, Turn.EAST, 146, 1046),
            (2, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 621, 1046),
            (3, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 621, 882),
            (4, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 846, 882),
            (5, Turn.FORWARD, Turn.LEFT, Turn.WEST, 846, 710),
            (6, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 621, 710),
            (7, Turn.FORWARD, Turn.LEFT, Turn.WEST, 621, 368),
            (8, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 371, 368),
            (9, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 371, 526),
            (10, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 120, 526),
            (11, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 120, 50),
            (12, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1112, 50),
            (13, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1112, 202),
            (14, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 862, 202),
            (15, Turn.INVERTED, Turn.LEFT, Turn.EAST, 862, 366),
            (16, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1108, 366),
            (17, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1108, 686),
            (18, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1806, 686),
            (19, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1806, 382),
            (20, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1580, 382),
            (21, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1580, 538),
            (22, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1344, 538),
            (23, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 1344, 184),
            (24, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1806, 184),
        ]

        for number, turn_type, answer, orientation, x, y in turns_1:

            Turn.objects.update_or_create(
                route=route_1,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        # Make sure number_of_turns matches
        # the actual number of Turn records.

        route_1.sync_turn_count()

        # -------------------------------------------------
        # Patient-1
        # -------------------------------------------------

        patient_1, _ = Patient.objects.update_or_create(
            patient_id="P-1",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-1
        # -------------------------------------------------

        Test.objects.filter(
            test_id="T-1"
        ).delete()

        Test.objects.create(
            test_id="T-1",
            patient=patient_1,
            route=route_1,
        )

        # =================================================
        # Route-2
        # =================================================

        route_2, _ = Route.objects.update_or_create(
            route_id="R-2",
            defaults={
                "name": "Route 2",
                "map_image": "maps/map2.png",
                "start_x": 126,
                "start_y": 1034,
                "number_of_turns": 24,
            },
        )

        turns_2 = [
            (1, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 126, 866),
            (2, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 382, 866),
            (3, Turn.FORWARD, Turn.LEFT, Turn.WEST, 382, 686),
            (4, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 122, 686),
            (5, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 122, 212),
            (6, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTHEAST, 404, 212),
            (7, Turn.INVERTED, Turn.LEFT, Turn.EAST, 700, 356),
            (8, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 844, 356),
            (9, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 844, 520),
            (10, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 608, 520),
            (11, Turn.INVERTED, Turn.LEFT, Turn.EAST, 608, 684),
            (12, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1072, 684),
            (13, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1072, 212),
            (14, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 834, 212),
            (15, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 834, 54),
            (16, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1816, 54),
            (17, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1816, 212),
            (18, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1598, 212),
            (19, Turn.INVERTED, Turn.RIGHT, Turn.SOUTHWEST, 1598, 742),
            (20, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1446, 868),
            (21, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1286, 868),
            (22, Turn.FORWARD, Turn.LEFT, Turn.SOUTHWEST, 1286, 702),
            (23, Turn.INVERTED, Turn.LEFT, Turn.EAST, 578, 1012),
            (24, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1816, 1012),
        ]

        for number, turn_type, answer, orientation, x, y in turns_2:
            Turn.objects.update_or_create(
                route=route_2,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_2.sync_turn_count()

        # -------------------------------------------------
        # Patient-2
        # -------------------------------------------------

        patient_2, _ = Patient.objects.update_or_create(
            patient_id="P-2",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-2
        # -------------------------------------------------

        Test.objects.filter(test_id="T-2").delete()

        Test.objects.create(
            test_id="T-2",
            patient=patient_2,
            route=route_2,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
        )
