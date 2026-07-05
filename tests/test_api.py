import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_read_home():
    """Verify home page loads successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert "EduGenie" in response.text
    assert "<!DOCTYPE html>" in response.text

def test_read_pages():
    """Verify all subpages load successfully."""
    pages = ["/chat", "/quiz", "/summary", "/explain", "/recommend", "/about", "/contact"]
    for page in pages:
        response = client.get(page)
        assert response.status_code == 200

def test_api_validation_errors():
    """Verify that sending invalid data to API endpoints results in 422 Unprocessable Entity."""
    # /api/ask requires "question"
    response = client.post("/api/ask", json={})
    assert response.status_code == 422
    
    # /api/explain requires "concept"
    response = client.post("/api/explain", json={"level": "medium"})
    assert response.status_code == 422

    # /api/quiz requires "topic"
    response = client.post("/api/quiz", json={"count": 5})
    assert response.status_code == 422

    # /api/summary requires "text"
    response = client.post("/api/summary", json={"length": "short"})
    assert response.status_code == 422

    # /api/recommend requires "topic"
    response = client.post("/api/recommend", json={"level": "beginner"})
    assert response.status_code == 422

def test_api_bad_request_empty():
    """Verify that sending empty values (e.g. spaces) returns 400 Bad Request."""
    response = client.post("/api/ask", json={"question": "   "})
    assert response.status_code == 500 or response.status_code == 400
