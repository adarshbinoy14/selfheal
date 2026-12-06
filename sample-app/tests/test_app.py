from fastapi.testclient import TestClient 
from main import app
import pytest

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
    assert response.json() == {"result": 499500,"service": "sample-app" }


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

