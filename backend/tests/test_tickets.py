from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ticket_analysis_uses_fallback_without_api_key() -> None:
    response = client.post(
        "/api/tickets/analyze",
        json={
            "title": "Payment failed after upgrade",
            "message": "Our business account was charged twice and the dashboard is unavailable after upgrade.",
            "customer_tier": "business",
            "product_area": "billing",
        },
    )
    data = response.json()

    assert response.status_code == 200
    assert data["priority"] == "urgent"
    assert data["escalation_required"] is True
    assert "billing" in data["tags"]
    assert data["suggested_reply"]

