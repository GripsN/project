# FitClub API

Учебный REST API для записи клиентов на тренировки. Python, FastAPI, Pydantic, SQLAlchemy, SQLite / PostgreSQL, pytest.

## Запуск (Python 3.11+)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

## PostgreSQL через Docker

```sh
docker compose up --build
```

Пароль в compose.yaml предназначен только для локальной разработки.

## API

| Метод | Путь | Назначение |
|---|---|---|
| POST | /clients | Создать клиента |
| GET | /clients | Список клиентов |
| POST | /trainings | Создать тренировку |
| GET | /trainings | Список тренировок |
| POST | /bookings | Записать клиента |
| GET | /bookings | Список записей |
| DELETE | /bookings/{booking_id} | Отменить запись |

Пример: POST /clients с `{"name":"Alex"}`, POST /trainings с `{"title":"Yoga"}`, затем POST /bookings с `{"client_id":1,"training_id":1}` (используйте реальные ID из ответов).

## Тесты

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Тесты используют отдельную SQLite в памяти. Проверяются запись, отмена, дублирование, отсутствующие сущности и валидация.

## Как устроен проект

main.py содержит ORM-модели, Pydantic-схемы и маршруты. Depends(get_db) предоставляет сессию БД на запрос. SQLAlchemy преобразует операции с объектами в SQL. Уникальное ограничение предотвращает повторную запись. HTTP 404 означает отсутствие объекта, 409 — конфликт, 422 — некорректные входные данные.

Это учебный MVP, созданный с помощью ИИ. Нет авторизации, расписания по времени, лимита мест и миграций Alembic. Не предназначен для production. Следующий шаг — самостоятельно добавить дату и время тренировки и тест для нового поля.
