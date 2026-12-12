# FastApi Template project

**Useful links:**

- [FastAPI](https://fastapi.tiangolo.com/)
- [Poetry dependencies](https://python-poetry.org/docs/managing-dependencies/))

## Installation

* Clone the repository

```shell
git clone https://github.com/bandirom/fastapi-template.git
```

* Install dependencies for local development

```shell
poetry install --extras dev
```

* Create a private `.env` file. Generate two independent JWT secrets with
  `openssl rand -hex 32` and replace both placeholders below with the command
  outputs. Do not use the placeholder values as secrets.

```dotenv
DATABASE_URI=postgresql+asyncpg://develop:develop@localhost/develop
REDIS_URL=redis://localhost:6379/0
POSTGRES_USER=develop
POSTGRES_PASSWORD=develop
POSTGRES_DB=develop
DEBUG=true
JWT__SECRET_KEY=replace-with-first-openssl-output
JWT__REFRESH_SECRET_KEY=replace-with-second-openssl-output
CORS__ALLOW_ORIGINS='["http://localhost:3000"]'
```

Swagger is enabled when `DEBUG=true`. To enable it in a non-debug environment,
set `SWAGGER__ENABLED=true`.

Redis is required for the shared authentication rate limits. The app checks the
Redis connection at startup and uses the configured `REDIS_URL`.

For a local app process connecting to the Compose database, keep `localhost` in
`DATABASE_URI`. For the app running inside Compose, use the Compose service name
`db` as the host; see the command below.

Passwords are stored with Argon2id, which generates and stores a unique random
salt as part of each encoded password hash. Existing bcrypt-only accounts need
a password reset before this version can authenticate them.

API errors use a single response envelope. Validation errors include safe field
messages without echoing submitted values:

```json
{
  "error": {
    "code": "validation.invalid_request",
    "message": "Request validation failed",
    "fields": [
      {
        "field": "body.email",
        "message": "Invalid email address"
      }
    ]
  }
}
```

## Run project

* Up only PostgreSQL and Redis in docker compose

```shell
docker compose up -d db redis
```

* Run project

```shell
python main.py
```

## Use Alembic for migrations

* Init Alembic (Already done in the project)

```shell
alembic init -t async alembic
```

* Check if Alembic works well

```shell
alembic current
```

* Generate migrations

```shell
alembic revision --autogenerate -m "migration_name"
```

* Migrate

```shell
alembic upgrade head
```

---

### Work with async DB

* Get users

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import User


async def get_users(session: AsyncSession):
    result = await session.execute(select(User))
    return result.scalars().all()
```

---

## Docker & docker compose

### Local development with docker compose

Run the complete stack in containers by overriding the database URL host with
`db`. URL-encode special characters in the database password.

```shell
DATABASE_URI=postgresql+asyncpg://develop:develop@db/develop docker compose up -d --build
```

### Production

* Build image
```shell
docker build -t fastapi-project -f docker/Dockerfile .
```

* (Optional) Run container
```shell
docker run --rm -it --env-file .env -p 8080:8080 --name fastapi-project fastapi-project
```
