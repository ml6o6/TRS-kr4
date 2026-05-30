# Контрольная работа №4 — Технологии разработки серверных приложений

## Установка

```bash
py -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
```

## Запуск приложения

```bash
uvicorn main:app --reload
# Swagger UI: http://localhost:8000/docs
```

## Задание 9.1 — Alembic миграции

```bash
# Применить обе миграции (создаёт таблицу products + добавляет поле description)
alembic upgrade head

# Откат на одну миграцию назад
alembic downgrade -1
```

## Задания 11.1 и 11.2 — Тесты

```bash
pytest -v                       # все тесты
pytest tests/test_sync.py -v   # 11.1 — синхронные (TestClient)
pytest tests/test_async.py -v  # 11.2 — асинхронные (httpx + Faker)
```