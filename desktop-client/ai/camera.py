import threading
import time
from queue import Queue
from pathlib import Path
from statistics import median
import sys

import cv2

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from .ear_calculator import EARCalculator
from .face_mesh_detector import FaceMeshDetector
from .head_pose_estimator import HeadPose, HeadPoseEstimator
from .mar_calculator import MARCalculator
from shared.config import CAMERA_INDEX, TARGET_FPS
from shared.constants import (
    CALIBRATION_SECONDS,
    EAR_THRESHOLD,
    HEAD_THRESHOLD,
    MAR_THRESHOLD,
    SMOOTHING_ALPHA,
)
from shared.models import AIData
from shared.queues import logic_queue


class Camera:
    def __init__(self, camera_index: int = CAMERA_INDEX, target_fps: int = TARGET_FPS) -> None:
        self.camera_index = camera_index
        self.target_fps = target_fps
        self._capture = None
        self._latest_frame = None
        self._lock = threading.Lock()
        self._thread = None
        self._running = threading.Event()

    def open(self) -> None:
        if self._capture is not None and self._capture.isOpened():
            return

        capture = cv2.VideoCapture(self.camera_index)
        if not capture.isOpened():
            raise RuntimeError(f"Cannot open webcam at index {self.camera_index}")

        capture.set(cv2.CAP_PROP_FPS, self.target_fps)
        self._capture = capture

    def read(self):
        self.open()
        success, frame = self._capture.read()
        if not success:
            return None

        with self._lock:
            self._latest_frame = frame

        return frame

    def start(self) -> None:
        self.open()
        if self._thread and self._thread.is_alive():
            return

        self._running.set()
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def _read_loop(self) -> None:
        frame_interval = 1.0 / self.target_fps if self.target_fps > 0 else 0.0
        while self._running.is_set():
            started_at = time.time()
            self.read()
            elapsed = time.time() - started_at
            if frame_interval > elapsed:
                time.sleep(frame_interval - elapsed)

    def get_latest_frame(self, copy: bool = True):
        with self._lock:
            if self._latest_frame is None:
                return None
            return self._latest_frame.copy() if copy else self._latest_frame

    def stop(self) -> None:
        self._running.clear()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self.release()

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.stop()


class CameraAIPipeline:
    def __init__(
        self,
        output_queue: Queue = logic_queue,
        camera_index: int = CAMERA_INDEX,
        target_fps: int = TARGET_FPS,
    ) -> None:
        self.output_queue = output_queue
        self.camera = Camera(camera_index=camera_index, target_fps=target_fps)
        self.detector = FaceMeshDetector()
        self.ear_calculator = EARCalculator()
        self.mar_calculator = MARCalculator()
        self.head_pose_estimator = HeadPoseEstimator()
        self.target_fps = target_fps
        self.calibration_frames = max(10, int(target_fps * CALIBRATION_SECONDS))
        self._head_pose_samples: list[HeadPose] = []
        self._head_pose_baseline: HeadPose | None = None
        self._smoothed_ear: float | None = None
        self._smoothed_mar: float | None = None
        self._smoothed_head_angle: float | None = None
        self._status_message = "Look straight for calibration"
        self._running = False

    def process_frame(self, frame) -> AIData | None:
        landmarks = self.detector.detect(frame)
        if landmarks is None:
            self._status_message = "No face detected"
            return None

        ear = self.ear_calculator.calculate(landmarks)
        mar = self.mar_calculator.calculate(landmarks)
        head_pose = self.head_pose_estimator.estimate(landmarks, frame.shape)

        if self._head_pose_baseline is None:
            self._collect_head_pose_baseline(head_pose)
            return None

        relative_head_pose = self.head_pose_estimator.relative_to(
            head_pose,
            self._head_pose_baseline,
        )
        head_angle = relative_head_pose.max_angle
        ear, mar, head_angle = self._smooth_values(ear, mar, head_angle)
        self._status_message = "Press r to recalibrate"

        return AIData(
            ear=ear,
            mar=mar,
            head_angle=head_angle,
            frame=frame,
            timestamp=time.time(),
        )

    def run(self, show_preview: bool = False) -> None:
        self._running = True
        frame_interval = 1.0 / self.target_fps if self.target_fps > 0 else 0.0
        self.camera.open()

        try:
            while self._running:
                started_at = time.time()
                frame = self.camera.read()
                if frame is None:
                    continue

                data = self.process_frame(frame)
                if data is not None:
                    self.output_queue.put(data)

                if show_preview:
                    self._show_preview(frame.copy(), data)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord("q"):
                        break
                    if key == ord("r"):
                        self.reset_calibration()

                elapsed = time.time() - started_at
                if frame_interval > elapsed:
                    time.sleep(frame_interval - elapsed)
        finally:
            self.stop()

    def reset_calibration(self) -> None:
        self._head_pose_samples.clear()
        self._head_pose_baseline = None
        self._smoothed_ear = None
        self._smoothed_mar = None
        self._smoothed_head_angle = None
        self._status_message = "Look straight for calibration"

    def _collect_head_pose_baseline(self, head_pose: HeadPose) -> None:
        self._head_pose_samples.append(head_pose)
        sample_count = len(self._head_pose_samples)

        if sample_count < self.calibration_frames:
            self._status_message = f"Calibrating head pose {sample_count}/{self.calibration_frames}"
            return

        self._head_pose_baseline = HeadPose(
            pitch=median(sample.pitch for sample in self._head_pose_samples),
            yaw=median(sample.yaw for sample in self._head_pose_samples),
            roll=median(sample.roll for sample in self._head_pose_samples),
        )
        self._head_pose_samples.clear()
        self._status_message = "Calibration complete"

    def _smooth_values(self, ear: float, mar: float, head_angle: float) -> tuple[float, float, float]:
        self._smoothed_ear = self._smooth_value(self._smoothed_ear, ear)
        self._smoothed_mar = self._smooth_value(self._smoothed_mar, mar)
        self._smoothed_head_angle = self._smooth_value(self._smoothed_head_angle, head_angle)

        return self._smoothed_ear, self._smoothed_mar, self._smoothed_head_angle

    @staticmethod
    def _smooth_value(previous: float | None, current: float) -> float:
        if previous is None:
            return current
        return (SMOOTHING_ALPHA * current) + ((1.0 - SMOOTHING_ALPHA) * previous)

    def stop(self) -> None:
        self._running = False
        self.camera.stop()
        self.detector.close()
        cv2.destroyAllWindows()

    def _show_preview(self, frame, data: AIData | None) -> None:
        cv2.putText(
            frame,
            self._status_message,
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2,
        )

        if data is None:
            cv2.imshow("DMS Camera AI", frame)
            return

        self._draw_metric(
            frame,
            f"EAR: {data.ear:.2f}/{EAR_THRESHOLD:.2f}",
            (20, 65),
            data.ear < EAR_THRESHOLD,
        )
        self._draw_metric(
            frame,
            f"MAR: {data.mar:.2f}/{MAR_THRESHOLD:.2f}",
            (20, 100),
            data.mar > MAR_THRESHOLD,
        )
        self._draw_metric(
            frame,
            f"HEAD: {data.head_angle:.1f}/{HEAD_THRESHOLD}",
            (20, 135),
            data.head_angle > HEAD_THRESHOLD,
        )

        cv2.imshow("DMS Camera AI", frame)

    @staticmethod
    def _draw_metric(frame, text: str, position: tuple[int, int], is_warning: bool) -> None:
        color = (0, 0, 255) if is_warning else (0, 255, 0)
        cv2.putText(
            frame,
            text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2,
        )


if __name__ == "__main__":
    CameraAIPipeline().run(show_preview=True)
