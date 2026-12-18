import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home(client):
    res = client.get("/")
    assert res.status_code == 200
    data = res.get_json()
    assert data["service"] == "gitops-devsecops-demo"


def test_status(client):
    res = client.get("/api/status")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_healthz(client):
    res = client.get("/healthz")
    assert res.status_code == 200


def test_readyz(client):
    res = client.get("/readyz")
    assert res.status_code == 200


def test_metrics(client):
    client.get("/api/status")
    res = client.get("/metrics")
    assert res.status_code == 200
    assert b"http_requests_total" in res.data
