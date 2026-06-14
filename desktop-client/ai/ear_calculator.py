from math import dist
from typing import Sequence


LEFT_EYE_INDICES = (33, 160, 158, 133, 153, 144)
RIGHT_EYE_INDICES = (362, 385, 387, 263, 373, 380)


def _point(landmarks: Sequence, index: int) -> tuple[float, float]:
    landmark = landmarks[index]
    return float(landmark.x), float(landmark.y)


def _eye_aspect_ratio(landmarks: Sequence, indices: tuple[int, int, int, int, int, int]) -> float:
    p1, p2, p3, p4, p5, p6 = (_point(landmarks, index) for index in indices)
    horizontal = dist(p1, p4)
    if horizontal == 0:
        return 0.0

    vertical_1 = dist(p2, p6)
    vertical_2 = dist(p3, p5)
    return (vertical_1 + vertical_2) / (2.0 * horizontal)


def calculate_ear(landmarks: Sequence) -> float:
    left_ear = _eye_aspect_ratio(landmarks, LEFT_EYE_INDICES)
    right_ear = _eye_aspect_ratio(landmarks, RIGHT_EYE_INDICES)
    return (left_ear + right_ear) / 2.0


class EARCalculator:
    def calculate(self, landmarks: Sequence) -> float:
        return calculate_ear(landmarks)
