"""Tests for the health check endpoint."""

from fastapi.testclient import TestClient


def test_health_check_returns_ok(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "service" in body
    assert "version" in body


def test_health_check_service_name(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.json()["service"] == "AI Document Processor"


def test_openapi_schema_accessible(client: TestClient):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "openapi" in response.json()
