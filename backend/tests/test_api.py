import os
from tempfile import TemporaryDirectory

def test_api_smoke():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        assert client.get("/api/v1/health").json()["status"] == "ok"
        assert client.get("/api/v1/opportunities").status_code == 200
        assert client.get("/api/v1/stats").status_code == 200
