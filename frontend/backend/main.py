from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import random

app = FastAPI()

# Allow frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Drone Backend Running"}

@app.get("/telemetry")
def telemetry():
    return {
        "altitude": random.randint(100, 150),
        "speed": random.randint(20, 50),
        "battery": random.randint(70, 100),
        "targets": random.randint(1, 5),
        "yaw": random.randint(0, 360),
    }