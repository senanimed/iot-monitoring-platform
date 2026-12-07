from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_normal_value_is_not_anomaly():
    response = client.post("/check", json={"sensor_id": "temp-1", "value": 25})
    assert response.status_code == 200
    assert response.json()["anomaly"] is False


def test_high_value_is_anomaly():
    response = client.post("/check", json={"sensor_id": "temp-1", "value": 45})
    assert response.status_code == 200
    assert response.json()["anomaly"] is True


def test_invalid_payload_is_rejected():
    response = client.post("/check", json={"sensor_id": "temp-1"})
    assert response.status_code == 422

def test_limit_value_is_not_anomaly():
    r = client.post("/check", json={"sensor_id": "temp-1", "value": 40})
    assert r.status_code == 200
    assert r.json()["anomaly"] is False