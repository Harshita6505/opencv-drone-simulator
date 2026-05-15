"""Drone action definitions and gesture command dataclass."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from time import time


class DroneAction(Enum):
    IDLE = auto()
    HOVER = auto()
    TAKEOFF = auto()
    LAND = auto()
    MOVE_FORWARD = auto()
    MOVE_BACKWARD = auto()
    MOVE_LEFT = auto()
    MOVE_RIGHT = auto()
    ROTATE_LEFT = auto()
    ROTATE_RIGHT = auto()
    PITCH_UP = auto()
    PITCH_DOWN = auto()
    EMERGENCY_STOP = auto()


@dataclass
class GestureCommand:
    action: DroneAction = DroneAction.IDLE
    intensity: float = 0.0
    timestamp: float = field(default_factory=time)
