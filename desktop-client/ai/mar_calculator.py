from math import dist
from typing import Sequence


MOUTH_CORNERS = (61, 291)
MOUTH_VERTICAL_PAIRS = (
    (13, 14),
    (82, 87),
    (312, 317),
)


def _point(landmarks: Sequence, index: int) -> tuple[float, float]:
    landmark = landmarks[index]
    return float(landmark.x), float(landmark.y)


def calculate_mar(landmarks: Sequence) -> float:
    left_corner, right_corner = (_point(landmarks, index) for index in MOUTH_CORNERS)
    horizontal = dist(left_corner, right_corner)
    if horizontal == 0:
        return 0.0

    vertical_sum = sum(
        dist(_point(landmarks, top), _point(landmarks, bottom))
        for top, bottom in MOUTH_VERTICAL_PAIRS
    )
    return vertical_sum / (len(MOUTH_VERTICAL_PAIRS) * horizontal)


class MARCalculator:
    def calculate(self, landmarks: Sequence) -> float:
        return calculate_mar(landmarks)
