import os

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Anomaly Service")
APP_VERSION = os.getenv("APP_VERSION", "1.1")

THRESHOLD = float(os.getenv("ANOMALY_THRESHOLD", "40"))


class Measurement(BaseModel):
    sensor_id: str
    value: float


@app.get("/health")
def health():
    return {"status": "ok", "version": APP_VERSION}


@app.post("/check")
def check(measurement: Measurement):
    return {
        "sensor_id": measurement.sensor_id,
        "value": measurement.value,
        "threshold": THRESHOLD,
        "anomaly": measurement.value > THRESHOLD,
    }