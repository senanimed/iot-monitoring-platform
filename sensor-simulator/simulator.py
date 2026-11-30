import os
import random
import time

import requests

INGESTION_API_URL = os.getenv(
    "INGESTION_API_URL", "http://localhost:8000/measurements"
)
INTERVAL = int(os.getenv("SEND_INTERVAL", "5"))
SENSORS = ["temp-1", "temp-2", "temp-3"]


def generate_measurement():
    sensor_id = random.choice(SENSORS)
    # Valeurs entre 20 et 50 : certaines dépasseront le seuil de 40
    value = round(random.uniform(20, 50), 1)
    return {"sensor_id": sensor_id, "value": value}


def main():
    print(f"Simulator started. Sending to {INGESTION_API_URL} every {INTERVAL}s")
    while True:
        data = generate_measurement()
        try:
            response = requests.post(INGESTION_API_URL, json=data, timeout=5)
            print(f"Sent {data} -> {response.status_code} {response.text}")
        except requests.exceptions.RequestException as error:
            print(f"Could not reach the API: {error}")
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()