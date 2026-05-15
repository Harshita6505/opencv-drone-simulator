# AI Gesture-Controlled 3D Drone Simulator

A real-time 3D drone simulator built using Python, OpenGL, MediaPipe, OpenCV, and Pygame.

The project allows users to control a virtual drone using hand gestures detected through a webcam.

---

# Features

- Real-time hand gesture recognition
- 3D drone rendering using OpenGL
- Physics-based drone movement
- Gesture-controlled navigation
- Webcam gesture tracking
- HUD overlay system
- Drone takeoff and landing simulation
- FPS monitoring

---

# Technologies Used

- Python
- OpenCV
- MediaPipe
- PyOpenGL
- Pygame
- NumPy

---

# Gesture Controls

| Gesture | Action |
|---|---|
| ✊ Fist | LAND |
| ☝ 1 Finger | MOVE FORWARD |
| ✌ 2 Fingers | MOVE BACKWARD |
| 🤟 3 Fingers | ROTATE LEFT |
| ✋ 4 Fingers | TAKEOFF |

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

---

# Run Project

```bash
python -m src.drone_sim
```

---

# Project Structure

```text
src/
├── gestures/
├── physics/
├── render/
├── ui/
├── utils/
└── drone_sim.py
```

---

# Future Improvements

- AI object detection using YOLO
- FPV drone camera
- Realistic drone model
- Tactical HUD
- Environment rendering
- Voice control
- Autonomous navigation

---
