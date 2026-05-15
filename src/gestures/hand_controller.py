"""Stable MediaPipe gesture recognition for drone control."""
from __future__ import annotations

from dataclasses import dataclass
from time import time
from typing import List, Tuple

import cv2
import mediapipe as mp
import numpy as np

from gestures.commands import DroneAction, GestureCommand

HandLandmark = mp.solutions.hands.HandLandmark


@dataclass(slots=True)
class HandObservation:
    landmarks: List
    handedness: str

    @property
    def wrist(self):
        return self.landmarks[HandLandmark.WRIST]


class HandGestureController:
    """Stable finger-count gesture controller."""

    def __init__(self) -> None:

        self._hands = mp.solutions.hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.8,
            min_tracking_confidence=0.8,
            model_complexity=1,
        )

        self._last_command = GestureCommand()

        # Stability system
        self._previous_action = DroneAction.HOVER
        self._stable_frames = 0
        self._required_frames = 8

    def process_frame(
        self,
        frame: np.ndarray,
    ) -> Tuple[GestureCommand, np.ndarray]:

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = self._hands.process(rgb)

        observations: List[HandObservation] = []

        if result.multi_hand_landmarks and result.multi_handedness:

            for hand_landmarks, handedness in zip(
                result.multi_hand_landmarks,
                result.multi_handedness,
            ):

                observations.append(
                    HandObservation(
                        landmarks=hand_landmarks.landmark,
                        handedness=handedness.classification[0].label.lower(),
                    )
                )

        command = self._interpret(observations)

        annotated = self._draw_annotations(
            frame.copy(),
            observations,
            command,
        )

        return command, annotated

    def _interpret(
        self,
        observations: List[HandObservation],
    ) -> GestureCommand:

        now = time()

        if not observations:
            return GestureCommand(
                action=DroneAction.HOVER,
                intensity=0.0,
                timestamp=now,
            )

        hand = observations[0]
        lm = hand.landmarks

        fingers = []

        # Ignore thumb completely (more stable)
        # Index
        fingers.append(
            1 if lm[HandLandmark.INDEX_FINGER_TIP].y
            < lm[HandLandmark.INDEX_FINGER_PIP].y
            else 0
        )

        # Middle
        fingers.append(
            1 if lm[HandLandmark.MIDDLE_FINGER_TIP].y
            < lm[HandLandmark.MIDDLE_FINGER_PIP].y
            else 0
        )

        # Ring
        fingers.append(
            1 if lm[HandLandmark.RING_FINGER_TIP].y
            < lm[HandLandmark.RING_FINGER_PIP].y
            else 0
        )

        # Pinky
        fingers.append(
            1 if lm[HandLandmark.PINKY_TIP].y
            < lm[HandLandmark.PINKY_PIP].y
            else 0
        )

        finger_count = sum(fingers)

        # Stable gesture mapping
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

        # ---------- Stability Filter ----------

        if detected_action == self._previous_action:
            self._stable_frames += 1
        else:
            self._stable_frames = 0
            self._previous_action = detected_action

        # Wait for stable frames
        if self._stable_frames < self._required_frames:
            detected_action = self._last_command.action

        command = GestureCommand(
            action=detected_action,
            intensity=1.0,
            timestamp=now,
        )

        self._last_command = command

        return command

    def _draw_annotations(
        self,
        frame: np.ndarray,
        observations: List[HandObservation],
        command: GestureCommand,
    ) -> np.ndarray:

        h, w, _ = frame.shape

        for obs in observations:

            for lm in obs.landmarks:

                cx = int(lm.x * w)
                cy = int(lm.y * h)

                cv2.circle(
                    frame,
                    (cx, cy),
                    5,
                    (0, 255, 0),
                    -1,
                )

        cv2.putText(
            frame,
            f"Gesture: {command.action.name}",
            (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            frame,
            "0=LAND 1=FORWARD 2=BACKWARD 3=ROTATE 4=TAKEOFF",
            (10, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2,
            cv2.LINE_AA,
        )

        return frame