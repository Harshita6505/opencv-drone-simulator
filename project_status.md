# Project Status — May 16, 2026

## Current state

The drone simulator is in a good working state and is ready for a full manual run-through.

### Working features
- MediaPipe Tasks-based gesture control
- Keyboard + gesture hybrid input
- FPV / third-person camera toggle
- YOLO object detection overlay
- YOLO frame throttling for better CPU usage
- Threaded detection worker
- Lightweight 3D environment rendering
- README updated to match the current setup
- Dependencies aligned with the current runtime on Windows / Python 3.13

### Notes
- `hand_landmarker.task` is expected in the project root.
- YOLO weights are cached locally after the first successful load.
- The simulator is designed to keep running even if YOLO is unavailable, but the current setup has been verified with YOLO available.

---

## Launch

```bash
cd <project-root>
.venv\Scripts\activate
python -m src.drone_sim
```

---

## Verification checklist

Work through these in order.

### 1. Startup (first 5 seconds)
- No import errors in the terminal
- OpenGL window opens with the ground plane and buildings visible
- Webcam feed appears in the overlay window
- Terminal should show the YOLO model loading line once, then go quiet

### 2. Gesture control (baseline)
- Show ✋ 4 fingers → drone lifts off
- Show ✊ fist → drone lands
- Show ☝ 1 finger → drone moves forward
- If gestures aren't registering, check that the webcam window has focus

### 3. Keyboard hybrid (press these, watch the HUD)
- W / S → forward / backward
- A / D → rotate left / right
- SPACE → takeoff
- L → land
- HUD should show `INPUT: KEYBOARD` while a key is held, `INPUT: GESTURE` when you release

### 4. FPV toggle
- Press V → camera snaps to drone's eye view, HUD shows `CAM: FPV`
- Press V again → back to third-person, `CAM: 3RD`
- In FPV mode, A/D rotation should feel like turning your head

### 5. YOLO toggle
- Point the webcam at yourself or a chair/person
- Press Y → HUD badge turns green, `YOLO ON [Y]`
- Bounding boxes should appear within 1–2 seconds (first inference is slower)
- Detection count appears at bottom of frame (`person:1` etc.)
- Press Y again → overlay clears, `YOLO OFF [Y]`
- Frame rate should not noticeably drop with YOLO on (threaded)

### 6. Environment
- Fly forward in third-person and confirm buildings are at fixed world positions
- Enable fog check — distant buildings should fade, not hard-clip
- Propeller discs should be visible and spinning at rotor positions

---

## Red flags to watch for

| Symptom | Likely cause | Quick fix |
|---|---|---|
| Webcam window freezes when YOLO on | Thread deadlock | Bump `YOLO_EVERY_N` to `5` |
| FPV camera rolls sideways | Up vector issue | Change `gluLookAt` up to `(0, 1, 0)` explicitly |
| Gestures stop working after V toggle | Focus lost to OpenGL window | Click webcam window to refocus |
| Buildings render black / invisible | Fog colour mismatch | Check `glClearColor` matches `GL_FOG_COLOR` |

---

## Current code highlights
- `src/drone_sim.py` wires together gesture input, keyboard override, FPV, and YOLO.
- `src/ai/object_detector.py` loads YOLO safely and fails gracefully if the model is unavailable.
- `src/ai/detection_thread.py` keeps YOLO inference off the main loop.
- `src/render/drone_renderer.py` includes the environment scene and FPV camera path.
- `src/gestures/hand_controller.py` uses the MediaPipe Tasks API for Python 3.13 compatibility.
