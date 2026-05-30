"""Задание 11.1 — синхронные юнит-тесты через TestClient."""
import pytest
from fastapi.testclient import TestClient

from main import app, users_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_users_db():
    users_db.clear()
    yield
    users_db.clear()


class TestCreateUser:
    def test_returns_201(self):
        response = client.post("/users", json={"username": "alice", "age": 25})
        assert response.status_code == 201

    def test_response_contains_correct_data(self):
        response = client.post("/users", json={"username": "bob", "age": 30})
        data = response.json()
        assert data["username"] == "bob"
        assert data["age"] == 30
        assert "id" in data

    def test_multiple_users_get_unique_ids(self):
        r1 = client.post("/users", json={"username": "u1", "age": 20})
        r2 = client.post("/users", json={"username": "u2", "age": 21})
        assert r1.json()["id"] != r2.json()["id"]


class TestGetUser:
    def test_existing_user_returns_200(self):
        created = client.post("/users", json={"username": "charlie", "age": 22}).json()
        response = client.get(f"/users/{created['id']}")
        assert response.status_code == 200
        assert response.json()["username"] == "charlie"

    def test_nonexistent_user_returns_404(self):
        response = client.get("/users/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestDeleteUser:
    def test_existing_user_returns_204(self):
        created = client.post("/users", json={"username": "dave", "age": 28}).json()
        assert client.delete(f"/users/{created['id']}").status_code == 204

    def test_nonexistent_user_returns_404(self):
        assert client.delete("/users/99999").status_code == 404

    def test_double_delete_returns_404(self):
        created = client.post("/users", json={"username": "eve", "age": 19}).json()
        client.delete(f"/users/{created['id']}")
        assert client.delete(f"/users/{created['id']}").status_code == 404

    def test_get_after_delete_returns_404(self):
        created = client.post("/users", json={"username": "frank", "age": 35}).json()
        client.delete(f"/users/{created['id']}")
        assert client.get(f"/users/{created['id']}").status_code == 404
