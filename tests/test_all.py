"""
Тесты для КР №4.
  - Задание 11.1: синхронные тесты через TestClient
  - Задание 11.2: асинхронные тесты через httpx.AsyncClient + ASGITransport + Faker
"""
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from faker import Faker

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import app, users_db

fake = Faker()


# ─────────────────────────────────────────────────────────────────────────────
# Фикстуры
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def clear_users_db():
    users_db.clear()
    yield
    users_db.clear()


@pytest_asyncio.fixture
async def async_client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client


sync_client = TestClient(app)


def fake_user() -> dict:
    return {"username": fake.user_name(), "age": fake.random_int(min=18, max=80)}


# ─────────────────────────────────────────────────────────────────────────────
# Задание 11.1 — синхронные тесты (TestClient)
# ─────────────────────────────────────────────────────────────────────────────

class TestCreateUserSync:
    def test_returns_201(self):
        response = sync_client.post("/users", json={"username": "alice", "age": 25})
        assert response.status_code == 201

    def test_response_structure(self):
        response = sync_client.post("/users", json={"username": "bob", "age": 30})
        data = response.json()
        assert "id" in data
        assert data["username"] == "bob"
        assert data["age"] == 30

    def test_unique_ids(self):
        r1 = sync_client.post("/users", json={"username": "u1", "age": 20})
        r2 = sync_client.post("/users", json={"username": "u2", "age": 21})
        assert r1.json()["id"] != r2.json()["id"]


class TestGetUserSync:
    def test_existing_user_returns_200(self):
        created = sync_client.post("/users", json={"username": "charlie", "age": 22}).json()
        response = sync_client.get(f"/users/{created['id']}")
        assert response.status_code == 200
        assert response.json()["username"] == "charlie"

    def test_nonexistent_user_returns_404(self):
        response = sync_client.get("/users/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestDeleteUserSync:
    def test_delete_returns_204(self):
        created = sync_client.post("/users", json={"username": "dave", "age": 28}).json()
        assert sync_client.delete(f"/users/{created['id']}").status_code == 204

    def test_double_delete_returns_404(self):
        created = sync_client.post("/users", json={"username": "eve", "age": 19}).json()
        sync_client.delete(f"/users/{created['id']}")
        assert sync_client.delete(f"/users/{created['id']}").status_code == 404

    def test_get_after_delete_returns_404(self):
        created = sync_client.post("/users", json={"username": "frank", "age": 35}).json()
        sync_client.delete(f"/users/{created['id']}")
        assert sync_client.get(f"/users/{created['id']}").status_code == 404


# ─────────────────────────────────────────────────────────────────────────────
# Задание 11.2 — асинхронные тесты (httpx + Faker)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_async_create_user_returns_201(async_client: AsyncClient):
    response = await async_client.post("/users", json=fake_user())
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_async_create_user_response_matches_input(async_client: AsyncClient):
    payload = fake_user()
    data = (await async_client.post("/users", json=payload)).json()
    assert data["username"] == payload["username"]
    assert data["age"] == payload["age"]
    assert "id" in data


@pytest.mark.asyncio
async def test_async_get_existing_user(async_client: AsyncClient):
    created = (await async_client.post("/users", json=fake_user())).json()
    response = await async_client.get(f"/users/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


@pytest.mark.asyncio
async def test_async_get_nonexistent_user_returns_404(async_client: AsyncClient):
    response = await async_client.get("/users/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_async_delete_user_returns_204(async_client: AsyncClient):
    created = (await async_client.post("/users", json=fake_user())).json()
    assert (await async_client.delete(f"/users/{created['id']}")).status_code == 204


@pytest.mark.asyncio
async def test_async_double_delete_returns_404(async_client: AsyncClient):
    created = (await async_client.post("/users", json=fake_user())).json()
    await async_client.delete(f"/users/{created['id']}")
    assert (await async_client.delete(f"/users/{created['id']}")).status_code == 404


@pytest.mark.asyncio
async def test_async_get_after_delete_returns_404(async_client: AsyncClient):
    created = (await async_client.post("/users", json=fake_user())).json()
    await async_client.delete(f"/users/{created['id']}")
    assert (await async_client.get(f"/users/{created['id']}")).status_code == 404


@pytest.mark.asyncio
async def test_async_user_with_min_age(async_client: AsyncClient):
    response = await async_client.post("/users", json={"username": fake.user_name(), "age": 18})
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_async_user_with_long_username(async_client: AsyncClient):
    response = await async_client.post(
        "/users", json={"username": fake.pystr(min_chars=50, max_chars=100), "age": 25}
    )
    assert response.status_code == 201
