"""API contract tests."""

from fastapi.testclient import TestClient

from architecture_review_agent.api import create_app


def test_health_and_readiness_use_mock_provider() -> None:
    client = TestClient(create_app())

    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/readyz").json() == {"status": "ready", "provider": "mock"}


def test_review_endpoint_is_explicitly_non_evaluative() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/v1/reviews",
        json={"document_id": "synthetic-001", "content": "A synthetic system description."},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "foundation_check"
    assert payload["findings"] == []
    assert payload["metadata"]["provider"] == "mock"
    assert "No architecture analysis was performed" in payload["summary"]


def test_review_endpoint_rejects_empty_content() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/reviews", json={"document_id": "synthetic-001", "content": ""})

    assert response.status_code == 422
