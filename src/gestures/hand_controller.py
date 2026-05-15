from __future__ import annotations

"""MediaPipe Tasks-based gesture recognition for drone control.

This module ports the previous `mp.solutions.hands` based code to the
MediaPipe Tasks API (mediapipe>=0.10). It preserves the previous
`process_frame` interface returning (GestureCommand, annotated_frame)
and retains the simple stability filter used by the original code.
"""

from time import time
from typing import List, Tuple
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import numpy as np

from gestures.commands import DroneAction, GestureCommand


# Locate the task model in the repository root (user placed it there)
MODEL_PATH = str(Path(__file__).resolve().parents[2] / "hand_landmarker.task")


class HandGestureController:
    """Finger-count gesture controller using MediaPipe Tasks HandLandmarker."""

    def __init__(self) -> None:
        BaseOptions = mp_python.BaseOptions
        HandLandmarker = vision.HandLandmarker
        HandLandmarkerOptions = vision.HandLandmarkerOptions
        RunningMode = vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self._detector = HandLandmarker.create_from_options(options)

        # Stability helpers (match original project's behavior)
        self._last_command = GestureCommand()
        self._previous_action = DroneAction.HOVER
        self._stable_frames = 0
        self._required_frames = 8

    def process_frame(self, frame: np.ndarray) -> Tuple[GestureCommand, np.ndarray]:
        """Process a BGR frame and return (GestureCommand, annotated_frame)."""

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self._detector.detect(mp_image)

        finger_count = 0
        landmarks = None
        if getattr(result, "hand_landmarks", None):
            landmarks = result.hand_landmarks[0]
            finger_count = self._count_fingers(landmarks)

        command = self._interpret_count(finger_count)

        annotated = self._draw_annotations(frame.copy(), landmarks, command)

        return command, annotated

    def _count_fingers(self, landmarks: List) -> int:
        """Count extended fingers from Tasks NormalizedLandmark list."""
        # Tip and PIP indices for index/middle/ring/pinky
        finger_tips = [8, 12, 16, 20]
        finger_pips = [6, 10, 14, 18]
        thumb_tip = 4
        thumb_ip = 3

        count = 0
        # Thumb: assume right-hand orientation; compare x positions
        try:
            if landmarks[thumb_tip].x < landmarks[thumb_ip].x:
                count += 1
        except Exception:
            pass

        for tip, pip in zip(finger_tips, finger_pips):
            try:
                if landmarks[tip].y < landmarks[pip].y:
                    count += 1
            except Exception:
                pass

        return count

    def _interpret_count(self, finger_count: int) -> GestureCommand:
        now = time()

        if finger_count == 0:
            detected_action = DroneAction.LAND
        elif finger_count == 1:
            detected_action = DroneAction.MOVE_FORWARD
        elif finger_count == 2:
            detected_action = DroneAction.MOVE_BACKWARD
        elif finger_count == 3:
            detected_action = DroneAction.ROTATE_LEFT
        elif finger_count == 4:
            detected_action = DroneAction.TAKEOFF
        else:
            detected_action = DroneAction.HOVER

        # Stability filter
        if detected_action == self._previous_action:
            self._stable_frames += 1
        else:
            self._stable_frames = 0
            self._previous_action = detected_action

        if self._stable_frames < self._required_frames:
            detected_action = self._last_command.action

        command = GestureCommand(action=detected_action, intensity=1.0, timestamp=now)
        self._last_command = command
        return command

    def _draw_annotations(self, frame: np.ndarray, landmarks: List | None, command: GestureCommand) -> np.ndarray:
        h, w, _ = frame.shape

        if landmarks is not None:
            for lm in landmarks:
                cx = int(lm.x * w)
                cy = int(lm.y * h)
                cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

        cv2.putText(frame, f"Gesture: {command.action.name}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, "0=LAND 1=FORWARD 2=BACKWARD 3=ROTATE 4=TAKEOFF", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)

        return frame

    def close(self) -> None:
        try:
            self._detector.close()
        except Exception:
            pass
