"""Drone physics simulation: state, motion, and propeller RPM."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

import config
from gestures.commands import DroneAction, GestureCommand


@dataclass
class DroneState:
    position: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.float32))
    velocity: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.float32))
    rotation: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.float32))  # roll, pitch, yaw
    angular_velocity: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.float32))
    propeller_speed: float = 0.0
    status: str = "IDLE"


class DronePhysics:
    """Simulates 6-DOF quadcopter dynamics."""

    def __init__(self) -> None:
        self._state = DroneState()
        self._airborne = False
        self._target_throttle = 0.0

    def step(self, command: GestureCommand, dt: float) -> DroneState:
        s = self._state
        action = command.action
        intensity = command.intensity

        # ── state machine ──────────────────────────────────────────────
        if action == DroneAction.EMERGENCY_STOP:
            s.velocity[:] = 0.0
            s.angular_velocity[:] = 0.0
            self._target_throttle = 0.0
            self._airborne = False
            s.status = "E-STOP"

        elif action == DroneAction.TAKEOFF:
            self._airborne = True
            self._target_throttle = 1.0
            s.status = "TAKEOFF"

        elif action == DroneAction.LAND:
            self._target_throttle = max(0.0, self._target_throttle - 0.5 * dt)
            if s.position[1] <= 0.01:
                self._airborne = False
                self._target_throttle = 0.0
                s.status = "LANDED"
            else:
                s.status = "LAND"

        elif action == DroneAction.HOVER:
            self._target_throttle = 0.6 if self._airborne else 0.0
            s.status = "HOVER"

        else:
            s.status = action.name

        # ── propeller RPM ──────────────────────────────────────────────
        target_rpm = config.PROPELLER_BASE_SPEED + self._target_throttle * (
            config.PROPELLER_MAX_SPEED - config.PROPELLER_BASE_SPEED
        )
        s.propeller_speed += (target_rpm - s.propeller_speed) * min(dt * 8.0, 1.0)

        if not self._airborne:
            s.position[1] = max(0.0, s.position[1] + s.velocity[1] * dt)
            s.velocity[:] *= 0.5
            s.angular_velocity[:] *= 0.5
            s.rotation[:] *= 0.9
            return s

        # ── gravity + thrust ───────────────────────────────────────────
        thrust = self._target_throttle * config.THROTTLE_FORCE / config.DRONE_MASS
        gravity_acc = config.GRAVITY  # negative
        net_vertical = gravity_acc + thrust
        s.velocity[1] += net_vertical * dt

        # ── movement forces ────────────────────────────────────────────
        yaw = s.rotation[2]
        forward = np.array([np.sin(yaw), 0.0, -np.cos(yaw)], dtype=np.float32)

        move_force = 25.0 * intensity
        if action == DroneAction.MOVE_FORWARD:
            s.velocity += forward * move_force * dt
        elif action == DroneAction.MOVE_BACKWARD:
            s.velocity -= forward * move_force * dt

        # ── rotation ──────────────────────────────────────────────────
        yaw_rate = 5.0 * intensity
        pitch_rate = 1.0 * intensity
        if action == DroneAction.ROTATE_RIGHT:
            s.angular_velocity[2] += yaw_rate * dt
        elif action == DroneAction.ROTATE_LEFT:
            s.angular_velocity[2] -= yaw_rate * dt
        elif action == DroneAction.PITCH_UP:
            s.angular_velocity[1] += pitch_rate * dt
        elif action == DroneAction.PITCH_DOWN:
            s.angular_velocity[1] -= pitch_rate * dt
        else:
            # auto-level
            s.angular_velocity[0] *= config.ANGULAR_DAMPING
            s.angular_velocity[1] *= config.ANGULAR_DAMPING

        s.angular_velocity[2] *= config.ANGULAR_DAMPING

        # ── integrate ─────────────────────────────────────────────────
        s.velocity *= config.LINEAR_DAMPING ** dt
        s.position += s.velocity * dt
        s.rotation += s.angular_velocity * dt

        # clamp roll/pitch for visual stability
        s.rotation[0] = np.clip(s.rotation[0], -0.4, 0.4)
        s.rotation[1] = np.clip(s.rotation[1], -0.4, 0.4)

        # ground clamp
        if s.position[1] < 0.0:
            s.position[1] = 0.0
            s.velocity[1] = 0.0
            self._airborne = False

        return s
