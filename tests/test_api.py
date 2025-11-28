from fastapi.testclient import TestClient
from app.main import app
from app import schemas
import pytest

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to AI SEO Content Generator API"}

def test_create_job():
    response = client.post(
        "/jobs",
        json={"topic": "test topic", "target_word_count": 1000}
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["status"] == "pending"
    assert data["input"]["topic"] == "test topic"

def test_get_job_404():
    response = client.get("/jobs/nonexistent-id")
    assert response.status_code == 404
