"""YOLO-based object detector using Ultralytics YOLOv8.

This is a lightweight wrapper that draws boxes for selected classes
and returns the annotated frame.
"""
from __future__ import annotations

import cv2
from typing import Dict


TARGETS = {"person", "car", "truck", "bus", "motorbike"}
COLORS = {"person": (0, 255, 100), "car": (0, 200, 255), "truck": (255, 180, 0), "bus": (255, 100, 0), "motorbike": (200, 0, 255)}


class ObjectDetector:
    def __init__(self, model: str = "yolov8n.pt", conf: float = 0.35) -> None:
        self.model = None
        self._model_name = model
        self.conf = conf
        self.counts: Dict[str, int] = {}
        self.available = False

        try:
            from ultralytics import YOLO

            self.model = YOLO(model)
            self.available = True
        except Exception:
            self.model = None
            self.available = False

    def detect(self, frame_bgr):
        if not self.available or self.model is None:
            self.counts = {}
            return frame_bgr

        # Ultralytics accepts BGR frames directly
        results = self.model(frame_bgr, verbose=False, conf=self.conf)[0]
        self.counts = {}

        for box in getattr(results, "boxes", []):
            try:
                cls_i = int(box.cls[0])
                conf = float(box.conf[0])
                name = self.model.names.get(cls_i, str(cls_i))
                if name not in TARGETS:
                    continue
                self.counts[name] = self.counts.get(name, 0) + 1
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                color = COLORS.get(name, (255, 255, 255))
                cv2.rectangle(frame_bgr, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame_bgr, f"{name} {conf:.2f}", (x1, max(12, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)
            except Exception:
                continue

        return frame_bgr

    def summary(self) -> str:
        return "  ".join(f"{k}:{v}" for k, v in self.counts.items())
