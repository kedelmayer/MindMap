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
        # Practice Test Patient
        # -------------------------------------------------

        patient_pr, _ = Patient.objects.update_or_create(
            patient_id="P-pr",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Practice Test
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

        # ================================================
        # Route-5
        # ================================================

        route_5, _ = Route.objects.update_or_create(
            route_id="R-5",
            defaults={
                "name": "Route 5",
                "map_image": "maps/map5.png",
                "start_x": 1836,
                "start_y": 523,
                "number_of_turns": 24,
            },
        )


        turns_5 = [
            (1, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1510, 523),
            (2, Turn.FORWARD, Turn.LEFT, Turn.NORTHWEST, 1511, 351),
            (3, Turn.FORWARD, Turn.LEFT, Turn.SOUTHWEST, 1318, 180),
            (4, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1118, 351),
            (5, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTHEAST, 809, 352),
            (6, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1167, 517),
            (7, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 775, 521),
            (8, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 777, 181),
            (9, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1142, 182),
            (10, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1142, 28),
            (11, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 57, 28),
            (12, Turn.INVERTED, Turn.LEFT, Turn.EAST, 58, 179),
            (13, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 425, 180),
            (14, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 425, 348),
            (15, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTHEAST, 90, 348),
            (16, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 419, 500),
            (17, Turn.INVERTED, Turn.LEFT, Turn.EAST, 420, 1042),
            (18, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1142, 1042),
            (19, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1142, 876),
            (20, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 781, 877),
            (21, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 782, 700),
            (22, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1140, 699),
            (23, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 1141, 535),
            (24, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1496, 535),
        ]

        for number, turn_type, answer, orientation, x, y in turns_5:
            Turn.objects.update_or_create(
                route=route_5,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_5.sync_turn_count()

        # ------------------------------------------------
        # Patient-5
        # ------------------------------------------------

        patient_5, _ = Patient.objects.update_or_create(
            patient_id="P-5",
            defaults={"provider": provider_1},
        )

        # ------------------------------------------------
        # Test-5
        # ------------------------------------------------

        Test.objects.filter(test_id="T-5").delete()

        Test.objects.create(
            test_id="T-5",
            patient=patient_5,
            route=route_5,
        )

        # ================================================
        # Route-6
        # ================================================

        route_6, _ = Route.objects.update_or_create(
            route_id="R-6",
            defaults={
                "name": "Route 6",
                "map_image": "maps/map6.png",
                "start_x": 49,
                "start_y": 49,
                "number_of_turns": 25,
            },
        )

        turns_6 = [
            (1, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 334, 49),
            (2, Turn.INVERTED, Turn.LEFT, Turn.EAST, 334, 612),
            (3, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 505, 613),
            (4, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 505, 440),
            (5, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTHEAST, 963, 439),
            (6, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1317, 249),
            (7, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 960, 249),
            (8, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 960, 68),
            (9, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1590, 68),
            (10, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1590, 437),
            (11, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1285, 437),
            (12, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1286, 616),
            (13, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTHEAST, 1562, 616),
            (14, Turn.FORWARD, Turn.RIGHT, Turn.SOUTH, 1896, 220),
            (15, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1898, 818),
            (16, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1593, 817),
            (17, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1594, 639),
            (18, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1279, 640),
            (19, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1280, 819),
            (20, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 960, 820),
            (21, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 960, 1018),
            (22, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 647, 1017),
            (23, Turn.FORWARD, Turn.LEFT, Turn.WEST, 648, 826),
            (24, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 332, 826),
            (25, Turn.FORWARD, Turn.LEFT, Turn.WEST, 332, 634),
        ]

        for number, turn_type, answer, orientation, x, y in turns_6:
            Turn.objects.update_or_create(
                route=route_6,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_6.sync_turn_count()

        # ------------------------------------------------
        # Patient-6
        # ------------------------------------------------

        patient_6, _ = Patient.objects.update_or_create(
            patient_id="P-6",
            defaults={"provider": provider_1},
        )

        # ------------------------------------------------
        # Test-6
        # ------------------------------------------------

        Test.objects.filter(test_id="T-6").delete()

        Test.objects.create(
            test_id="T-6",
            patient=patient_6,
            route=route_6,
        )
        # =================================================
        # Route-7
        # =================================================
        route_7, _ = Route.objects.update_or_create(
            route_id="R-7",
            defaults={
                "name": "Route 7",

                # These files live under MEDIA_ROOT.
                "map_image": "maps/map7.png",
                "start_x": 381,
                "start_y": 1030,

                "number_of_turns": 24,
            },
        )


        # -------------------------------------------------
        # Route-7 Turns
        # -------------------------------------------------

        #coordinates for 1980x1080 map
        turns_7 = [
            (1, Turn.FORWARD, Turn.LEFT, Turn.WEST, 382, 867),
            (2, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 24, 866),
            (3, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 24, 699),
            (4, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 359, 705),
            (5, Turn.FORWARD, Turn.LEFT, Turn.WEST, 361, 537),
            (6, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 27, 539),
            (7, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 30, 41),
            (8, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1122, 44),
            (9, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1122, 361),
            (10, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 778, 264),
            (11, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 773, 380),
            (12, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 414, 384),
            (13, Turn.INVERTED, Turn.LEFT, Turn.EAST, 417, 553),
            (14, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 764, 541),
            (15, Turn.INVERTED, Turn.LEFT, Turn.EAST, 764, 697),
            (16, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1157, 700),
            (17, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 1162, 536),
            (18, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1530, 539),
            (19, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1535, 701),
            (20, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1894, 700),
            (21, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1891, 207),
            (22, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1538, 204),
            (23, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1534, 374),
            (24, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1170, 369),
        ]
        for number, turn_type, answer, orientation, x, y in turns_7:
            Turn.objects.update_or_create(
                route=route_7,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_7.sync_turn_count()

        # -------------------------------------------------
        # Patient-7
        # -------------------------------------------------

        patient_7, _ = Patient.objects.update_or_create(
            patient_id="P-7",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-7
        # -------------------------------------------------

        Test.objects.filter(test_id="T-7").delete()

        Test.objects.create(
            test_id="T-7",
            patient=patient_7,
            route=route_7,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
        )
        # =================================================
        # Route-8
        # =================================================
        route_8, _ = Route.objects.update_or_create(
            route_id="R-8",
            defaults={
                "name": "Route 8",

                # These files live under MEDIA_ROOT.
                "map_image": "maps/map8.png",
                "start_x": 1893,
                "start_y": 210,

                "number_of_turns": 24,
            },
        )


        # -------------------------------------------------
        # Route-8 Turns
        # -------------------------------------------------

        #coordinates for 1980x1080 map
        turns_8 = [
            (1, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1559, 204),
            (2, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1561, 373),
            (3, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1889, 378),
            (4, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1890, 560),
            (5, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1542, 555),
            (6, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1542, 806),
            (7, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1891, 710),
            (8, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1889, 886),
            (9, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTH, 1544, 883),
            (10, Turn.INVERTED, Turn.RIGHT, Turn.WEST, 1544, 1042),
            (11, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 1155, 1040),
            (12, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1153, 867),
            (13, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 768, 864),
            (14, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 772, 716),
            (15, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1152, 610),
            (16, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1154, 537),
            (17, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 386, 533),
            (18, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 387, 376),
            (19, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 758, 481),
            (20, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 759, 230),
            (21, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 1167, 237),
            (22, Turn.INVERTED, Turn.LEFT, Turn.EAST, 1170, 471),
            (23, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.NORTH, 1509, 362),
            (24, Turn.FORWARD, Turn.LEFT, Turn.WEST, 1509, 186),
        ]

        for number, turn_type, answer, orientation, x, y in turns_8:
            Turn.objects.update_or_create(
                route=route_8,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )

        route_8.sync_turn_count()

        # -------------------------------------------------
        # Patient-8
        # -------------------------------------------------

        patient_8, _ = Patient.objects.update_or_create(
            patient_id="P-8",
            defaults={
                "provider": provider_1,
            },
        )

        # -------------------------------------------------
        # Test-8
        # -------------------------------------------------

        Test.objects.filter(test_id="T-8").delete()

        Test.objects.create(
            test_id="T-8",
            patient=patient_8,
            route=route_8,
        )


        self.stdout.write(
            self.style.SUCCESS(
                "Routes ready."
                "Open /test/<test_id>/ to start your test."
            )
        )

        # ================================================
        # Route-9
        # ================================================

        route_9, _ = Route.objects.update_or_create(
            route_id="R-9",
            defaults={
                "name": "Route 9",
                "map_image": "maps/map9.png",
                "start_x": 1280,
                "start_y": 105,
                "number_of_turns": 24,
            },
        )

        turns_9 = [
            (1, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 1282, 259),
            (2, Turn.INVERTED, Turn.RIGHT, Turn.SOUTHWEST, 1074, 450),
            (3, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.WEST, 965, 450),
            (4, Turn.FORWARD, Turn.LEFT, Turn.NORTH, 961, 216),
            (5, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 839, 216),
            (6, Turn.INVERTED, Turn.LEFT, Turn.SOUTHWEST, 645, 412),
            (7, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 645, 580),
            (8, Turn.LEFT_SHIFT, Turn.LEFT, Turn.SOUTHWEST, 336, 684),
            (9, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.EAST, 960, 684),
            (10, Turn.FORWARD, Turn.RIGHT, Turn.NORTH, 960, 570),
            (11, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.EAST, 1280, 570),
            (12, Turn.FORWARD, Turn.RIGHT, Turn.NORTH, 1280, 455),
            (13, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.EAST, 1352, 455),
            (14, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.SOUTHEAST, 1442, 542),
            (15, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.NORTHEAST, 1580, 505),
            (16, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 1580, 690),
            (17, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 1280, 690),
            (18, Turn.INVERTED, Turn.LEFT, Turn.SOUTH, 1280, 795),
            (19, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.EAST, 1580, 795),
            (20, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 1580, 930),
            (21, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.WEST, 965, 930),
            (22, Turn.FORWARD, Turn.LEFT, Turn.NORTH, 965, 805),
            (23, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 820, 805),
            (24, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.SOUTHWEST, 605, 920),
        ]

        for number, turn_type, answer, orientation, x, y in turns_9:
            Turn.objects.update_or_create(
                route=route_9,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )


        route_9.sync_turn_count()

        # ------------------------------------------------
        # Patient-9
        # ------------------------------------------------

        patient_9, _ = Patient.objects.update_or_create(
            patient_id="P-9",
            defaults={"provider": provider_1},
        )

        # ------------------------------------------------
        # Test-9
        # ------------------------------------------------

        Test.objects.filter(test_id="T-9").delete()

        Test.objects.create(
            test_id="T-9",
            patient=patient_9,
            route=route_9,
        )

        # ================================================
        # Route-10
        # ================================================

        route_10, _ = Route.objects.update_or_create(
            route_id="R-10",
            defaults={
                "name": "Route 10",
                "map_image": "maps/map10.png",
                "start_x": 645,
                "start_y": 990,
                "number_of_turns": 24,
            },
        )

        turns_10 = [
            (1, Turn.FORWARD, Turn.LEFT, Turn.WEST, 650, 780),
            (2, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.NORTH, 330, 780),
            (3, Turn.FORWARD, Turn.RIGHT, Turn.EAST, 330, 207),
            (4, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTHEAST, 472, 207),
            (5, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTH, 645, 430),
            (6, Turn.INVERTED, Turn.RIGHT, Turn.SOUTHWEST, 645, 567),
            (7, Turn.LEFT_SHIFT, Turn.LEFT, Turn.EAST, 366, 660),
            (8, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.SOUTHEAST, 965, 660),
            (9, Turn.FORWARD, Turn.LEFT, Turn.NORTHEAST, 1120, 852),
            (10, Turn.FORWARD, Turn.LEFT, Turn.NORTH, 1280, 709),
            (11, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 1280, 540),
            (12, Turn.FORWARD, Turn.RIGHT, Turn.NORTH, 965, 540),
            (13, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.EAST, 965, 423),
            (14, Turn.FORWARD, Turn.LEFT, Turn.NORTH, 1280, 423),
            (15, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 1280, 316),
            (16, Turn.FORWARD, Turn.RIGHT, Turn.NORTH, 965, 316),
            (17, Turn.LEFT_SHIFT, Turn.LEFT, Turn.WEST, 965, 210),
            (18, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.NORTHEAST, 595, 210),
            (19, Turn.RIGHT_SHIFT, Turn.RIGHT, Turn.EAST, 880, 72),
            (20, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 1280, 72),
            (21, Turn.RIGHT_SHIFT, Turn.LEFT, Turn.EAST, 1280, 210),
            (22, Turn.INVERTED, Turn.RIGHT, Turn.SOUTH, 1590, 210),
            (23, Turn.LEFT_SHIFT, Turn.RIGHT, Turn.WEST, 1590, 780),
            (24, Turn.INVERTED, Turn.LEFT, Turn.SOUTH, 1280, 780),
        ]

        for number, turn_type, answer, orientation, x, y in turns_10:
            Turn.objects.update_or_create(
                route=route_10,
                sequence_number=number,
                defaults={
                    "turn_type": turn_type,
                    "correct_direction": answer,
                    "car_orientation": orientation,
                    "turn_x": x,
                    "turn_y": y,
                },
            )


        route_10.sync_turn_count()

        # ------------------------------------------------
        # Patient-10
        # ------------------------------------------------

        patient_10, _ = Patient.objects.update_or_create(
            patient_id="P-10",
            defaults={"provider": provider_1},
        )

        # ------------------------------------------------
        # Test-10
        # ------------------------------------------------

        Test.objects.filter(test_id="T-10").delete()

        Test.objects.create(
            test_id="T-10",
            patient=patient_10,
            route=route_10,
        )
