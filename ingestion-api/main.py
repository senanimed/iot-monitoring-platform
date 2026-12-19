import os
import httpx
import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import JSONResponse

app = FastAPI(title="Ingestion API")
ANOMALY_URL = os.getenv("ANOMALY_SERVICE_URL", "http://localhost:8001/check")
APP_VERSION = os.getenv("APP_VERSION", "dev")

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "iot_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
    )


class Measurement(BaseModel):
    sensor_id: str
    value: float


@app.get("/health")
def health():
    try:
        conn = get_conn()
        conn.close()
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "unreachable", "version": APP_VERSION},
        )
    return {"status": "ok", "database": "up", "version": APP_VERSION}


@app.post("/measurements")
def create_measurement(m: Measurement):
    try:
        r = httpx.post(ANOMALY_URL, json={"sensor_id": m.sensor_id, "value": m.value}, timeout=5)
        r.raise_for_status()
        result = r.json()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="anomaly-service unavailable")

    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO measurements (sensor_id, value) VALUES (%s, %s) RETURNING id",
                (m.sensor_id, m.value),
            )
            mid = cur.fetchone()[0]
            if result.get("anomaly"):
                cur.execute(
                    "INSERT INTO anomalies (measurement_id, sensor_id, value, threshold) "
                    "VALUES (%s, %s, %s, %s)",
                    (mid, m.sensor_id, m.value, result.get("threshold", 40)),
                )
    finally:
        conn.close()
    return {"id": mid, "anomaly": bool(result.get("anomaly"))}


@app.get("/measurements")
def list_measurements(limit: int = 20):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, sensor_id, value, created_at FROM measurements ORDER BY id DESC LIMIT %s", (limit,))
            rows = cur.fetchall()
    finally:
        conn.close()
    return [{"id": r[0], "sensor_id": r[1], "value": float(r[2]), "created_at": str(r[3])} for r in rows]


@app.get("/anomalies")
def list_anomalies(limit: int = 20):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, measurement_id, sensor_id, value, threshold, created_at FROM anomalies ORDER BY id DESC LIMIT %s", (limit,))
            rows = cur.fetchall()
    finally:
        conn.close()
    return [{"id": r[0], "measurement_id": r[1], "sensor_id": r[2], "value": float(r[3]),
             "threshold": float(r[4]), "created_at": str(r[5])} for r in rows]