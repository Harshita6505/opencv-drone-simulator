# AI Gesture-Controlled 3D Drone Simulator

A real-time 3D drone simulator built with Python, OpenGL, MediaPipe Tasks, OpenCV, and Pygame.

Fly a virtual drone with webcam hand gestures, keyboard fallback controls, an FPV camera toggle,
YOLO object detection, and a lightweight 3D environment scene.

---

# Features

- Real-time hand gesture recognition with the MediaPipe Tasks API
- Keyboard + gesture hybrid control
- 3D drone rendering using OpenGL
- Physics-based drone movement
- Webcam gesture tracking
- HUD overlay system
- FPV / third-person camera toggle
- YOLOv8 object detection overlay
- YOLO frame throttling for better CPU usage
- Simple 3D environment rendering with ground, runway, and buildings
- Drone takeoff and landing simulation
- FPS monitoring
- Graceful fallback if YOLO is unavailable

---

# Technologies Used

- Python
- OpenCV
- MediaPipe Tasks
- PyOpenGL
- Pygame
- NumPy
- Ultralytics YOLOv8
- Torch / TorchVision

---

# Gesture Controls

| Gesture | Action |
|---|---|
| ✊ Fist | LAND |
| ☝ 1 Finger | MOVE FORWARD |
| ✌ 2 Fingers | MOVE BACKWARD |
| 🤟 3 Fingers | ROTATE LEFT |
| ✋ 4 Fingers | TAKEOFF |

Gesture control uses the `hand_landmarker.task` model in the project root.

## Keyboard Controls

| Key | Action |
|---|---|
| W | MOVE FORWARD |
| S | MOVE BACKWARD |
| A | ROTATE LEFT |
| D | ROTATE RIGHT |
| SPACE | TAKEOFF |
| L | LAND |
| V | Toggle FPV camera |
| Y | Toggle YOLO overlay |

Keyboard controls take priority over gestures while a key is held down.

---

# Installation

## Clone Repository

```bash
git clone https://github.com/Harshita6505/opencv-drone-simulator.git
cd opencv-drone-simulator
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

Activate:

### Windows

```bash
.venv\Scripts\activate
```

### Linux/macOS

```bash
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

On Windows with Python 3.13, `ultralytics` may pull large Torch wheels the first time.
If the install feels slow, install the CPU wheels first and then rerun the requirements step:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install ultralytics
```

This project uses the MediaPipe Tasks API, so the legacy `mp.solutions` hand-tracking code is
not required.

The simulator expects these model files in the project root:

- `hand_landmarker.task`
- `yolov8n.pt` (downloaded automatically on first YOLO run if missing)

If you are on Windows with Python 3.13, the MediaPipe Tasks API is used instead of the legacy
`mp.solutions` API.

---

# Run Project

```bash
python -m src.drone_sim
```

### Runtime controls

- `Y` toggles YOLO detection overlays
- `V` toggles FPV camera
- `Esc` exits the simulator

When YOLO is enabled, detections are throttled to reduce CPU usage and the most recent annotated
frame is reused between detection passes.

If the YOLO dependency is missing, the simulator still runs and simply skips the detection overlay.

---

# Troubleshooting

## Camera not found

- Make sure your webcam is not being used by another app.
- If the default camera index does not work, adjust `CAMERA_INDEX` in `src/config.py`.

## Hand tracking fails on startup

- Confirm `hand_landmarker.task` exists in the project root.
- Reinstall dependencies inside the active virtual environment.

## YOLO overlay does not appear

- Press `Y` to enable the overlay.
- Wait for the first model download if this is the first run.
- If needed, run `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`
	and then `pip install ultralytics`.

## Performance feels slow

- YOLO is already throttled to every 3 frames.
- Close other apps that use the camera or GPU.
- Use the FPV toggle only when needed.

---

# Project Structure

```text
src/
├── ai/
├── gestures/
├── physics/
├── render/
├── ui/
├── utils/
└── drone_sim.py
```

---

# Notes

- The project uses the MediaPipe Tasks API because it works cleanly on Python 3.13.
- The YOLO wrapper is written to fail gracefully if the detector cannot load.
- The environment rendering is intentionally lightweight so it stays real-time on CPU-only systems.

---
