"""Background worker for non-blocking object detection."""
from __future__ import annotations

import queue
import threading


class DetectionThread:
    def __init__(self, detector):
        self.detector = detector
        self._in = queue.Queue(maxsize=1)
        self._out = queue.Queue(maxsize=1)
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        while not self._stop.is_set():
            try:
                frame = self._in.get(timeout=0.1)
                result = self.detector.detect(frame)
                if not self._out.full():
                    self._out.put(result)
            except queue.Empty:
                continue

    def submit(self, frame):
        """Non-blocking — drops frame if thread is busy (fine for video)."""
        if not self._in.full():
            self._in.put(frame.copy())

    def get_result(self):
        """Returns latest result or None if not ready yet."""
        try:
            return self._out.get_nowait()
        except queue.Empty:
            return None

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=2)
