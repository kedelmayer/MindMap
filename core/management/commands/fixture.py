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

        # =================================================
        # Practice Test Route
        # =================================================

        route_pr, _ = Route.objects.update_or_create(
            route_id="R-pr",
            defaults={
                "name": "Route pr",
                "map_image": "maps/practice_test_map.png",
                "start_x": 504,
                "start_y": 1070,
                "number_of_turns": 10,
            },
        )

        turns_pr = [
            (1, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 504, 930),
            (2, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 685, 930),
            (3, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 685, 750),
            (4, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTHWEST, 1130, 750),
            (5, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 530, 388),
            (6, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1595, 388),
            (7, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1595, 568),
            (8, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1414, 568),
            (9, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1414, 750),
            (10, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1890, 750),
        ]

        for number, turn_type, answer, orientation, x, y in turns_pr:
            Turn.objects.update_or_create(
                route=route_pr,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_pr.sync_turn_count()

        # -------------------------------------------------
        # Patient-3
        # -------------------------------------------------

        patient_pr, _ = Patient.objects.update_or_create(
            patient_id="P-pr",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-3
        # -------------------------------------------------

        Test.objects.filter(test_id="T-pr").delete()

        Test.objects.create(
            test_id="T-pr",
            patient=patient_pr,
            route=route_pr,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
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

        # =================================================
        # Route-3
        # =================================================

        route_3, _ = Route.objects.update_or_create(
            route_id="R-3",
            defaults={
                "name": "Route 3",
                "map_image": "maps/map3.png",
                "start_x": 262,
                "start_y": 1033,
                "number_of_turns": 24,
            },
        )

        turns_3 = [
            (1, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 262, 932),
            (2, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 385, 932),
            (3, Turn.FORWARD, Turn.LEFT, Turn.WEST, 385, 752),
            (4, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 204, 752),
            (5, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 204, 568),
            (6, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 627, 568),
            (7, Turn.FORWARD, Turn.LEFT, Turn.WEST, 627, 385),
            (8, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 502, 385),
            (9, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 502, 208),
            (10, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1408, 208),
            (11, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1408, 385),
            (12, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1596, 385),
            (13, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1596, 570),
            (14, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1410, 570),
            (15, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1410, 750),
            (16, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1110, 750),
            (17, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1110, 570),
            (18, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 805, 570),
            (19, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 805, 750),
            (20, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 690, 750),
            (21, Turn.INVERTED, Turn.LEFT, Turn.EAST, 690, 930),
            (22, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTHEAST, 1590, 930),
            (23, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1780, 750),
            (24, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1780, 1050),
        ]

        for number, turn_type, answer, orientation, x, y in turns_3:
            Turn.objects.update_or_create(
                route=route_3,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_3.sync_turn_count()

        # -------------------------------------------------
        # Patient-3
        # -------------------------------------------------

        patient_3, _ = Patient.objects.update_or_create(
            patient_id="P-3",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-3
        # -------------------------------------------------

        Test.objects.filter(test_id="T-3").delete()

        Test.objects.create(
            test_id="T-3",
            patient=patient_3,
            route=route_3,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
        )

        
        # =================================================
        # Route-4
        # =================================================

        route_4, _ = Route.objects.update_or_create(
            route_id="R-4",
            defaults={
                "name": "Route 4",
                "map_image": "maps/map4.png",
                "start_x": 1715,
                "start_y": 1055,
                "number_of_turns": 24,
            },
        )

        turns_4 = [
            (1, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1715, 875),
            (2, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1410, 875),
            (3, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1410, 1050),
            (4, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1230, 1050),
            (5, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 1230, 685),
            (6, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1655, 685),
            (7, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1655, 505),
            (8, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1050, 505),
            (9, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1050, 685),
            (10, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 505, 685),
            (11, Turn.INVERTED, Turn.LEFT, Turn.EAST, 505, 872),
            (12, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 750, 872),
            (13, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 750, 1050),
            (14, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 380, 1050),
            (15, Turn.FORWARD, Turn.LEFT, Turn.WEST, 380, 875),
            (16, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTHEAST, 55, 875),
            (17, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 660, 150),
            (18, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1050, 150),
            (19, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1050, 325),
            (20, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1412, 325),
            (21, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 1412, 150),
            (22, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTHEAST, 1512, 150),
            (23, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1680, 325),
            (24, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1893, 325),
        ]

        for number, turn_type, answer, orientation, x, y in turns_4:
            Turn.objects.update_or_create(
                route=route_4,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_4.sync_turn_count()

        # -------------------------------------------------
        # Patient-4
        # -------------------------------------------------

        patient_4, _ = Patient.objects.update_or_create(
            patient_id="P-4",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-4
        # -------------------------------------------------

        Test.objects.filter(test_id="T-4").delete()

        Test.objects.create(
            test_id="T-4",
            patient=patient_4,
            route=route_4,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
        )
