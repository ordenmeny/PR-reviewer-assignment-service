# PR Reviewer Assignment Service

Сервис для автоматического назначения ревьюеров на Pull Request'ы.

## Запуск

```bash
docker-compose up --build
```

API будет доступен на `http://localhost:8080`, healthcheck: `GET /health`.
Swagger UI: `http://localhost:8080/docs`.

## Переменные окружения

Для запуска с настройками по умолчанию файл `.env` не нужен: значения уже заданы в `docker-compose.yml` и `app/config.py`.

Если нужно переопределить настройки, скопируйте пример:

```bash
cp .env.example .env
```

На Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Доступные переменные:

- `POSTGRES_DB` - имя базы PostgreSQL.
- `POSTGRES_USER` - пользователь PostgreSQL.
- `POSTGRES_PASSWORD` - пароль PostgreSQL.
- `DATABASE_URL` - строка подключения SQLAlchemy для API.

## Локальная разработка

С `uv` вручную активировать виртуальное окружение не обязательно:

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```


## Примеры запросов

```bash
curl -X POST http://localhost:8080/team/add \
  -H "Content-Type: application/json" \
  -d '{"team_name":"backend","members":[{"user_id":"u1","username":"Ivan","is_active":true},{"user_id":"u2","username":"Anton","is_active":true},{"user_id":"u3","username":"Petr","is_active":true}]}'

curl -X POST http://localhost:8080/pullRequest/create \
  -H "Content-Type: application/json" \
  -d '{"pull_request_id":"pr-1001","pull_request_name":"Add search","author_id":"u1"}'

curl "http://localhost:8080/users/getReview?user_id=u2"

curl "http://localhost:8080/stats/assignments"
```

## Статистика

`GET /stats/assignments` возвращает текущее количество назначений ревью по пользователям и PR.
Пользователи и PR без назначений в ответ не включаются.

Пример ответа:

```json
{
  "by_user": [
    {"user_id": "u2", "username": "Anton", "assignments_count": 1}
  ],
  "by_pull_request": [
    {"pull_request_id": "pr-1001", "pull_request_name": "Add search", "assignments_count": 2}
  ]
}
```

## Линтер

Конфигурация Ruff находится в `pyproject.toml`.

Включены группы правил:

- `E` - базовые ошибки стиля pycodestyle.
- `F` - ошибки Pyflakes.
- `I` - сортировка импортов.
- `UP` - подсказки по современному Python.
- `B` - проверки flake8-bugbear.

Запуск:

```bash
uv run ruff check .
```

## Допущения

- Один пользователь принадлежит одной команде, потому что схема `User` содержит одно поле `team_name`.
- Если подходящих ревьюеров больше двух, сервис выбирает детерминированно: сортирует активных кандидатов по `user_id` и берёт первых двух. Это делает поведение воспроизводимым для автотестов.
- При `reassign` новый ревьюер выбирается из команды заменяемого ревьюера, сортировкой по `user_id`; автор PR, старый ревьюер и уже назначенные ревьюеры исключаются.
- В `POST /pullRequest/reassign` используется поле `old_user_id`. В примере OpenAPI встречается `old_reviewer_id`, но в `required` и `properties` указано `old_user_id`.
