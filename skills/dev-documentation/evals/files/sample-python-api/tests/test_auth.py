from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_is_public():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_users_endpoint_requires_bearer_token():
    response = client.get("/users/")

    assert response.status_code == 401


def test_users_endpoint_accepts_development_token():
    response = client.get(
        "/users/",
        headers={"Authorization": "Bearer sample-token"},
    )

    assert response.status_code == 200
