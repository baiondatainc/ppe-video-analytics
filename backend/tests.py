"""Tests for PPE Detection API."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    """Test health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_create_stream():
    """Test stream creation."""
    payload = {
        "source_type": "file",
        "source_path": "/tmp/test.mp4",
        "fps": 5,
        "resolution": "640x640",
    }
    response = client.post("/streams/create", json=payload)
    assert response.status_code == 200
    assert "stream_id" in response.json()


def test_get_stream():
    """Test get stream state."""
    # First create a stream
    payload = {
        "source_type": "file",
        "source_path": "/tmp/test.mp4",
        "fps": 5,
        "resolution": "640x640",
    }
    create_response = client.post("/streams/create", json=payload)
    stream_id = create_response.json()["stream_id"]

    # Then get it
    response = client.get(f"/streams/{stream_id}")
    assert response.status_code == 200
    assert response.json()["stream_id"] == stream_id


def test_get_nonexistent_stream():
    """Test get nonexistent stream."""
    response = client.get("/streams/nonexistent")
    assert response.status_code == 404


def test_stop_stream():
    """Test stream stop."""
    # First create a stream
    payload = {
        "source_type": "file",
        "source_path": "/tmp/test.mp4",
        "fps": 5,
        "resolution": "640x640",
    }
    create_response = client.post("/streams/create", json=payload)
    stream_id = create_response.json()["stream_id"]

    # Then stop it
    response = client.post(f"/streams/{stream_id}/stop")
    assert response.status_code == 200
    assert response.json()["status"] == "stopped"
