"""Задание 11.2 — асинхронные тесты через httpx.AsyncClient + ASGITransport + Faker."""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from faker import Faker

from main import app, users_db

fake = Faker()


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


def fake_user() -> dict:
    return {"username": fake.user_name(), "age": fake.random_int(min=18, max=80)}


# ── Создание пользователя ────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_user_returns_201(async_client):
    response = await async_client.post("/users", json=fake_user())
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_user_response_matches_input(async_client):
    payload = fake_user()
    data = (await async_client.post("/users", json=payload)).json()
    assert data["username"] == payload["username"]
    assert data["age"] == payload["age"]
    assert "id" in data


@pytest.mark.asyncio
async def test_create_user_unique_ids(async_client):
    r1 = (await async_client.post("/users", json=fake_user())).json()
    r2 = (await async_client.post("/users", json=fake_user())).json()
    assert r1["id"] != r2["id"]


# ── Получение пользователя ───────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_existing_user_returns_200(async_client):
    created = (await async_client.post("/users", json=fake_user())).json()
    response = await async_client.get(f"/users/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


@pytest.mark.asyncio
async def test_get_nonexistent_user_returns_404(async_client):
    response = await async_client.get("/users/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ── Удаление пользователя ────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_delete_existing_user_returns_204(async_client):
    created = (await async_client.post("/users", json=fake_user())).json()
    assert (await async_client.delete(f"/users/{created['id']}")).status_code == 204


@pytest.mark.asyncio
async def test_delete_nonexistent_user_returns_404(async_client):
    assert (await async_client.delete("/users/99999")).status_code == 404


@pytest.mark.asyncio
async def test_double_delete_returns_404(async_client):
    created = (await async_client.post("/users", json=fake_user())).json()
    await async_client.delete(f"/users/{created['id']}")
    assert (await async_client.delete(f"/users/{created['id']}")).status_code == 404


@pytest.mark.asyncio
async def test_get_after_delete_returns_404(async_client):
    created = (await async_client.post("/users", json=fake_user())).json()
    await async_client.delete(f"/users/{created['id']}")
    assert (await async_client.get(f"/users/{created['id']}")).status_code == 404


# ── Граничные значения ───────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_user_with_min_age(async_client):
    response = await async_client.post("/users", json={"username": fake.user_name(), "age": 18})
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_user_with_long_username(async_client):
    payload = {"username": fake.pystr(min_chars=50, max_chars=100), "age": 25}
    assert (await async_client.post("/users", json=payload)).status_code == 201
