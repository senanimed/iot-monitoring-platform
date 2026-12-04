import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Ingestion API")

ANOMALY_SERVICE_URL = os.getenv(
    "ANOMALY_SERVICE_URL", "http://localhost:8001/check"
)


class Measurement(BaseModel):
    sensor_id: str
    value: float


@app.get("/health")
def health():
    return {"status": "ok", "service": "ingestion-api"}


@app.post("/measurements")
def create_measurement(measurement: Measurement):
    try:
        response = httpx.post(
            ANOMALY_SERVICE_URL, json=measurement.model_dump(), timeout=5.0
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502, detail=f"Anomaly service error: {exc}"
        )
    return response.json()