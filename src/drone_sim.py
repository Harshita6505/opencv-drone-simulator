"""Entry point for the 3D gesture-controlled drone simulator."""
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

import cv2
import numpy as np
import pygame
from pygame.locals import DOUBLEBUF, OPENGL, RESIZABLE

import config
from gestures.commands import DroneAction, GestureCommand
from gestures.hand_controller import HandGestureController
from physics.drone_state import DronePhysics
from render.drone_renderer import DroneRenderer
from ui.hud import draw_status_panel
from utils.timers import FrameTimer
from ai.object_detector import ObjectDetector
from ai.detection_thread import DetectionThread


_yolo_frame_count = 0
YOLO_EVERY_N = 3


def command_from_keyboard(keys) -> tuple[bool, GestureCommand]:
    """Return (is_keyboard_controlled, command) for the current key state."""

    if keys[pygame.K_w]:
        return True, GestureCommand(action=DroneAction.MOVE_FORWARD, intensity=1.0)
    if keys[pygame.K_s]:
        return True, GestureCommand(action=DroneAction.MOVE_BACKWARD, intensity=1.0)
    if keys[pygame.K_a]:
        return True, GestureCommand(action=DroneAction.ROTATE_LEFT, intensity=1.0)
    if keys[pygame.K_d]:
        return True, GestureCommand(action=DroneAction.ROTATE_RIGHT, intensity=1.0)
    if keys[pygame.K_SPACE]:
        return True, GestureCommand(action=DroneAction.TAKEOFF, intensity=1.0)
    if keys[pygame.K_l]:
        return True, GestureCommand(action=DroneAction.LAND, intensity=1.0)

    return False, GestureCommand(action=DroneAction.HOVER, intensity=0.0)


def init_camera(index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        # fall back without backend hint (Linux/macOS)
        cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        raise RuntimeError("Unable to access webcam")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
    cap.set(cv2.CAP_PROP_FPS, 60)
    return cap


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Gesture Drone Simulator")
    pygame.display.set_mode(
        (config.WINDOW_WIDTH, config.WINDOW_HEIGHT), DOUBLEBUF | OPENGL | RESIZABLE
    )
    clock = pygame.time.Clock()

    renderer = DroneRenderer((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    renderer.initialize()

    gesture_controller = HandGestureController()
    physics = DronePhysics()
    fps_timer = FrameTimer()
    fpv_mode = False
    detector = ObjectDetector()
    det_thread = DetectionThread(detector)
    yolo_enabled = False
    _latest_detection = None

    try:
        camera = init_camera(config.CAMERA_INDEX)
    except RuntimeError as err:
        pygame.quit()
        raise SystemExit(err) from err

    running = True
    dt = 0.0
    _yolo_frame_count = 0
    try:
        while running:
            dt = clock.tick(config.MAX_FPS) / 1000.0
            if dt <= 0:
                dt = 1e-6

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    renderer.resize(event.w, event.h)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_v:
                    fpv_mode = not fpv_mode
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_y:
                    yolo_enabled = not yolo_enabled

            ret, frame = camera.read()
            if not ret:
                print("Camera frame lost", file=sys.stderr)
                break

            frame = cv2.flip(frame, 1)
            gesture_command, annotated = gesture_controller.process_frame(frame)

            keyboard_active, keyboard_command = command_from_keyboard(
                pygame.key.get_pressed()
            )
            command = keyboard_command if keyboard_active else gesture_command

            _yolo_frame_count += 1
            if yolo_enabled:
                if _yolo_frame_count % YOLO_EVERY_N == 0:
                    det_thread.submit(frame)

                result = det_thread.get_result()
                if result is not None:
                    _latest_detection = result

                if _latest_detection is not None:
                    frame = _latest_detection.copy()

            color = (0, 255, 100) if yolo_enabled else (100, 100, 100)
            cv2.putText(
                frame,
                "YOLO ON  [Y]" if yolo_enabled else "YOLO OFF [Y]",
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
            )
            if yolo_enabled and detector.counts:
                cv2.putText(
                    frame,
                    detector.summary(),
                    (10, frame.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (200, 200, 200),
                    1,
                )

            state = physics.step(command, dt)
            fps_value = fps_timer.tick()

            renderer.draw(state, fps_value, dt, fpv_mode=fpv_mode)
            pygame.display.flip()

            hud_frame = draw_status_panel(
                annotated,
                command,
                state,
                fps_value,
                input_mode="KEYBOARD" if keyboard_active else "GESTURE",
                camera_mode="FPV" if fpv_mode else "3RD",
            )
            cv2.imshow("Gesture Tracker", hud_frame)
            if cv2.waitKey(1) & 0xFF == 27:
                running = False

    finally:
        det_thread.stop()
        camera.release()
        cv2.destroyAllWindows()
        pygame.quit()


if __name__ == "__main__":
    main()
