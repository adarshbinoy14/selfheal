import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_state():
    client.post("/reset")
    yield
    client.post("/reset")


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "sample-app"}


def test_work_ok():
    response = client.get("/work")
    assert response.status_code == 200
    assert response.json() == {"result": 499500, "service": "sample-app"}


def test_breaks_makes_health_503_and_work_500():
    response = client.post("/break")
    assert response.status_code == 200

    health_response = client.get("/health")
    assert health_response.status_code == 503

    work_response = client.get("/work")
    assert work_response.status_code == 500


def test_reset_restores_health_and_work():
    break_response = client.post("/break")
    assert break_response.status_code == 200

    health_response = client.get("/health")
    assert health_response.status_code == 503

    work_response = client.get("/work")
    assert work_response.status_code == 500

    response = client.post("/reset")
    assert response.status_code == 200

    health_responses = client.get("/health")
    assert health_responses.status_code == 200

    work_responses = client.get("/work")
    assert work_responses.status_code == 200


def metric_value(series):
    text = client.get("/metrics").text
    for line in text.splitlines():
        if line.startswith(series + " "):
            return float(line.split()[-1])
    return 0.0


HEALTH_200 = 'http_requests_total{method="GET",path="/health",status="200"}'
HEALTH_503 = 'http_requests_total{method="GET",path="/health",status="503"}'


def test_metrics_endpoint_returns_text_format():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "# TYPE http_requests_total counter" in response.text


def test_health_call_raises_counter():
    before = metric_value(HEALTH_200)
    client.get("/health")
    assert metric_value(HEALTH_200) == before + 1


def test_metrics_endpoint_is_not_counted():
    client.get("/metrics")
    assert 'path="/metrics"' not in client.get("/metrics").text


def test_503_after_break_is_counted():
    client.post("/break")
    before = metric_value(HEALTH_503)
    client.get("/health")
    assert metric_value(HEALTH_503) == before + 1
