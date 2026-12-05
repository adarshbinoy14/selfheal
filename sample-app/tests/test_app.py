from fastapi.testclient import TestClient 
from main import app

client = TestClient(app)

def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "sample-app"}


def test_work_ok():
    response = client.get("/work")
    assert response.status_code == 200
    assert response.json() == {"result": 499500,"service": "sample-app" }