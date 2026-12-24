# Task Tracker

REST-сервис личных задач: Django REST Framework, PostgreSQL, JWT, Argon2id.

## Требования
Python 3.12+, PostgreSQL.

## Установка
```
git clone <ссылка на репозиторий> TaskTracker
cd TaskTracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## База данных
Выполняется администратором PostgreSQL:
```bash
psql -d postgres -c "CREATE ROLE user_tt LOGIN CREATEDB PASSWORD 'ваш_пароль';"
psql -d postgres -c "CREATE DATABASE tasktracker OWNER user_tt;"
```

## Настройка
```bash
cp .env.example .env
```
Заполните в `.env` пароль базы, `SECRET_KEY` и `JWT_SECRET`.
Секрет: `python -c "import secrets; print(secrets.token_hex(32))"`

## Запуск
```bash
python manage.py migrate
python manage.py runserver
```
Swagger: http://127.0.0.1:8000/docs

## Тесты
```bash
pytest
```

## API
| Метод | Путь | Доступ | Ответы |
|---|---|---|---|
| POST | /auth/register | публичный | 201, 400, 409 |
| POST | /auth/login | публичный | 200, 400, 401 |
| GET | /users/me | Bearer | 200, 401 |
| GET | /tasks | Bearer | 200, 401 |
| POST | /tasks | Bearer | 201, 400, 401 |
| GET, PATCH | /tasks/{id} | Bearer | 200, 400, 401, 404 |
| DELETE | /tasks/{id} | Bearer | 204, 401, 404 |

## Пример запроса
```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user1@example.com","password":"Pass12345678"}'
```

## Архитектура
- `taskTracker/models.py`: модели User и Task
- `taskTracker/serializers.py`: валидация и формат данных
- `taskTracker/views.py`: обработчики запросов и проверка владельца
- `taskTracker/security.py`: выпуск JWT
- `taskTracker/authentication.py`: проверка JWT
- `taskTracker/errors.py`: обработка ошибок

## Использование ИИ
использовался для проверки кода на соблюдение ТЗ, поиска ошибок, составление файла README, обсуждение вопросов по составлению проекта, функций, помощь в составлении тесткейсов.
