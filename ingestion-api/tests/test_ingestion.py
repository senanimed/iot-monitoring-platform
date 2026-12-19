from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


class FakeCursor:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, *args, **kwargs):
        pass

    def fetchone(self):
        return (1,)

    def fetchall(self):
        return []


class FakeConn:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def cursor(self):
        return FakeCursor()

    def close(self):
        pass


class FakeResponse:
    def __init__(self, anomaly):
        self.anomaly = anomaly

    def raise_for_status(self):
        pass

    def json(self):
        return {"anomaly": self.anomaly, "threshold": 40}


class HealthFakeConn:
    def close(self):
        pass


def test_health_ok(monkeypatch):
    monkeypatch.setattr(main, "get_conn", lambda: HealthFakeConn())
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["database"] == "up"
    assert "version" in r.json()


def test_health_returns_503_when_database_down(monkeypatch):
    def fail():
        raise Exception("database down")

    monkeypatch.setattr(main, "get_conn", fail)
    r = client.get("/health")
    assert r.status_code == 503
    assert r.json()["database"] == "unreachable"


def test_post_normal_measurement(monkeypatch):
    monkeypatch.setattr(main, "get_conn", lambda: FakeConn())
    monkeypatch.setattr(main.httpx, "post", lambda *a, **k: FakeResponse(False))
    r = client.post("/measurements", json={"sensor_id": "temp-1", "value": 25})
    assert r.status_code == 200
    assert r.json()["anomaly"] is False


def test_post_abnormal_measurement(monkeypatch):
    monkeypatch.setattr(main, "get_conn", lambda: FakeConn())
    monkeypatch.setattr(main.httpx, "post", lambda *a, **k: FakeResponse(True))
    r = client.post("/measurements", json={"sensor_id": "temp-1", "value": 45})
    assert r.status_code == 200
    assert r.json()["anomaly"] is True


def test_invalid_payload():
    r = client.post("/measurements", json={"sensor_id": "temp-1"})
    assert r.status_code == 422


def test_anomaly_service_down(monkeypatch):
    def boom(*args, **kwargs):
        raise main.httpx.ConnectError("service down")

    monkeypatch.setattr(main, "get_conn", lambda: FakeConn())
    monkeypatch.setattr(main.httpx, "post", boom)
    r = client.post("/measurements", json={"sensor_id": "temp-1", "value": 25})
    assert r.status_code == 502


def test_list_measurements_empty(monkeypatch):
    monkeypatch.setattr(main, "get_conn", lambda: FakeConn())
    r = client.get("/measurements")
    assert r.status_code == 200
    assert r.json() == []


def test_list_anomalies_empty(monkeypatch):
    monkeypatch.setattr(main, "get_conn", lambda: FakeConn())
    r = client.get("/anomalies")
    assert r.status_code == 200
    assert r.json() == []