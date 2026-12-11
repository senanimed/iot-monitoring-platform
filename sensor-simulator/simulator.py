import os
import random
import time

import requests

URL = os.getenv("INGESTION_API_URL", "http://localhost:8000/measurements")
SENSORS = ["temp-1", "temp-2", "temp-3"]
INTERVAL = int(os.getenv("INTERVAL", "5"))


def make_value():
    if random.random() < 0.2:
        return round(random.uniform(40.1, 60), 1)
    return round(random.uniform(15, 39), 1)


while True:
    payload = {"sensor_id": random.choice(SENSORS), "value": make_value()}
    try:
        r = requests.post(URL, json=payload, timeout=5)
        print(f"Sent {payload} -> {r.status_code}", flush=True)
    except requests.RequestException as e:
        print(f"Error: {e}", flush=True)
    time.sleep(INTERVAL)