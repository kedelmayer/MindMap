"""Final road endpoints for the bundled 1920 x 1080 maps."""

# Filename: ((last scored turn x, y), (finish x, y))
ROUTE_FINISHES = {
    "practice_test_map.png": ((1890, 750), (1894, 1048)),
    "map1.png": ((1806, 184), (1806, 330)),
    "map2.png": ((1816, 1012), (1816, 910)),
    "map3.png": ((1780, 1050), (1888, 1050)),
    "map4.png": ((1893, 325), (1893, 20)),
    "map5.png": ((1496, 535), (1496, 1040)),
    "map6.png": ((332, 634), (52, 634)),
    "map7.png": ((1170, 369), (1166, 44)),
    "map8.png": ((1509, 186), (38, 186)),
    "map9.png": ((605, 920), (60, 922)),
    "map10.png": ((1280, 780), (1283, 980)),
}


def get_route_finish(route, turns):
    turns = list(turns)
    filename = str(route.map_image.name).rsplit("/", 1)[-1]
    entry = ROUTE_FINISHES.get(filename)

    if not entry or not turns:
        return None

    expected_last_turn, finish = entry
    last_turn = turns[-1]

    # Avoid using this endpoint if the route's final turn has changed.
    if (last_turn.turn_x, last_turn.turn_y) != expected_last_turn:
        return None

    return {
        "x": finish[0] / 1920 * 100,
        "y": finish[1] / 1080 * 100,
    }
