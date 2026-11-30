from fastapi.testclient import TestClient

import api
from app_config import Settings
from agents import ShoppingWorkflowError
from api import app


def test_health_endpoint(monkeypatch):
    monkeypatch.setattr(
        api,
        "get_settings",
        lambda: Settings(groq_api_key="test-key"),
    )
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recommendation_error_includes_execution_trace(monkeypatch):
    class FailedAssistant:
        async def run(self, query):
            raise ShoppingWorkflowError(
                "product search failed",
                [{"kind": "tool", "name": "product_search", "status": "error"}],
            )

    monkeypatch.setattr(
        api,
        "get_settings",
        lambda: Settings(groq_api_key="test-key"),
    )
    monkeypatch.setattr(api, "ShoppingAssistant", lambda settings: FailedAssistant())

    with TestClient(app) as client:
        response = client.post("/recommend", json={"query": "black jeans"})

    assert response.status_code == 502
    assert response.json()["execution_trace"] == [
        {"kind": "tool", "name": "product_search", "status": "error"}
    ]
