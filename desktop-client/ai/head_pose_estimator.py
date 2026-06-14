from dataclasses import dataclass
from typing import Sequence

import cv2
import numpy as np


FACE_2D_INDICES = (1, 152, 33, 263, 61, 291)

FACE_3D_MODEL = np.array(
    [
        (0.0, 0.0, 0.0),
        (0.0, -330.0, -65.0),
        (-225.0, 170.0, -135.0),
        (225.0, 170.0, -135.0),
        (-150.0, -150.0, -125.0),
        (150.0, -150.0, -125.0),
    ],
    dtype=np.float64,
)


@dataclass(frozen=True)
class HeadPose:
    pitch: float
    yaw: float
    roll: float

    @property
    def max_angle(self) -> float:
        return max(abs(self.pitch), abs(self.yaw), abs(self.roll))


class HeadPoseEstimator:
    @staticmethod
    def _normalize_angle(angle: float) -> float:
        angle = ((angle + 180.0) % 360.0) - 180.0
        if angle > 90.0:
            return 180.0 - angle
        if angle < -90.0:
            return -180.0 - angle
        return angle

    def relative_to(self, pose: HeadPose, baseline: HeadPose) -> HeadPose:
        return HeadPose(
            pitch=self._normalize_angle(pose.pitch - baseline.pitch),
            yaw=self._normalize_angle(pose.yaw - baseline.yaw),
            roll=self._normalize_angle(pose.roll - baseline.roll),
        )

    def estimate(self, landmarks: Sequence, frame_shape: tuple[int, ...]) -> HeadPose:
        height, width = frame_shape[:2]
        face_2d = np.array(
            [
                (landmarks[index].x * width, landmarks[index].y * height)
                for index in FACE_2D_INDICES
            ],
            dtype=np.float64,
        )

        focal_length = float(width)
        camera_matrix = np.array(
            [
                [focal_length, 0.0, width / 2.0],
                [0.0, focal_length, height / 2.0],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float64,
        )
        dist_coeffs = np.zeros((4, 1), dtype=np.float64)

        success, rotation_vector, translation_vector = cv2.solvePnP(
            FACE_3D_MODEL,
            face_2d,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE,
        )
        if not success:
            return HeadPose(0.0, 0.0, 0.0)

        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        projection_matrix = cv2.hconcat((rotation_matrix, translation_vector))
        _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(projection_matrix)

        pitch, yaw, roll = (
            self._normalize_angle(float(angle))
            for angle in euler_angles.flatten()
        )
        return HeadPose(pitch=pitch, yaw=yaw, roll=roll)

    def estimate_head_angle(self, landmarks: Sequence, frame_shape: tuple[int, ...]) -> float:
        return self.estimate(landmarks, frame_shape).max_angle
