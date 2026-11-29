from fastapi.testclient import TestClient
from app import app

def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert "data_loaded" in response.json()
