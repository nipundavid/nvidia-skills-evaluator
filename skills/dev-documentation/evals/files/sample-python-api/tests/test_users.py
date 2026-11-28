from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
AUTH_HEADERS = {"Authorization": "Bearer sample-token"}


def test_list_users_returns_seed_user():
    response = client.get("/users/", headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert response.json()[0]["email"] == "ada@example.test"


def test_create_user_returns_created_user():
    response = client.post(
        "/users/",
        headers=AUTH_HEADERS,
        json={"name": "Grace Hopper", "email": "grace@example.test"},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Grace Hopper"
