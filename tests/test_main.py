#Test cases go here
import pytest
from flask import json
from agent import app
from unittest.mock import patch

API_KEY = "Secret@123"

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# -------------------------------
# Helper function to add auth header
# -------------------------------
def auth_headers():
    return {"X-API-Key": API_KEY, "Content-Type": "application/json"}

# -------------------------------
# Test Build Endpoint
# -------------------------------
@patch("subprocess.run")
def test_build_image(mock_run, client):
    mock_run.return_value.stdout = "Successfully built"
    mock_run.return_value.returncode = 0

    response = client.post(
        "/build",
        json={"path": ".", "tag": "test-image:latest"},
        headers=auth_headers()
    )
    data = json.loads(response.data)
    assert response.status_code == 200
    assert "id" in data
    assert data["status"] == "queued"

# -------------------------------
# Test Status Endpoint
# -------------------------------
def test_status_unknown_build(client):
    response = client.get("/status/unknown", headers=auth_headers())
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data["status"] == "Unknown build id"

# -------------------------------
# Test Logs Endpoint
# -------------------------------
def test_logs_unknown_build(client):
    response = client.get("/logs/unknown", headers=auth_headers())
    data = json.loads(response.data)
    assert response.status_code == 200
    assert data["logs"] == "No logs found"

# -------------------------------
# Test Run Container Endpoint
# -------------------------------
@patch("subprocess.run")
def test_run_container(mock_run, client):
    mock_run.return_value.stdout = "container-id\n"
    mock_run.return_value.stderr = ""
    response = client.post(
        "/run",
        json={"tag": "test-image:latest", "name": "my-container"},
        headers=auth_headers()
    )
    data = json.loads(response.data)
    assert "container-id" in data["output"]

# -------------------------------
# Test Stop Container Endpoint
# -------------------------------
@patch("subprocess.run")
def test_stop_container(mock_run, client):
    mock_run.return_value.stdout = "my-container\n"
    response = client.post(
        "/stop",
        json={"name": "my-container"},
        headers=auth_headers()
    )
    data = json.loads(response.data)
    assert "my-container" in data["output"]

# -------------------------------
# Test Containers Endpoint
# -------------------------------
@patch("subprocess.run")
def test_list_containers(mock_run, client):
    mock_run.return_value.stdout = "123abc my-container Up 10s\n"
    response = client.get("/containers", headers=auth_headers())
    data = json.loads(response.data)
    assert "123abc my-container Up 10s" in data["containers"][0]
