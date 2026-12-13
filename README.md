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

The project currently requires Python 3.14 or newer. Ruff handles both linting
and formatting; format changes with `poetry run ruff format .`, and check them
with `poetry run ruff format --check .`. Run lint checks with
`poetry run ruff check .`.

* Create a private `.env` file. Generate two independent JWT secrets with
  `openssl rand -hex 32` and replace both placeholders below with the command
  outputs. Do not use the placeholder values as secrets.

```dotenv
REDIS_URL=redis://localhost:6379/0
POSTGRES_USER=develop
POSTGRES_PASSWORD=develop
POSTGRES_DB=develop
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DEBUG=true
JWT__SECRET_KEY=replace-with-first-openssl-output
JWT__REFRESH_SECRET_KEY=replace-with-second-openssl-output
JWT__ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT__REFRESH_TOKEN_EXPIRE_MINUTES=14400
PASSWORD__ARGON2_TIME_COST=2
PASSWORD__ARGON2_MEMORY_COST_KIB=19456
PASSWORD__ARGON2_PARALLELISM=1
CORS__ALLOW_ORIGINS='["http://localhost:3000"]'
```

Swagger is enabled when `DEBUG=true`. To enable it in a non-debug environment,
set `SWAGGER__ENABLED=true`.

Redis is required for the shared authentication rate limits. The app checks the
Redis connection at startup and uses the configured `REDIS_URL`.

`PostgresSettings` groups the `POSTGRES_USER`, `POSTGRES_PASSWORD`,
`POSTGRES_DB`, `POSTGRES_HOST`, and `POSTGRES_PORT` values. Root `Settings`
exposes the composed async PostgreSQL URL as `database_uri`. Special characters
in the username, password, and database name are URL-encoded during construction.
Use `POSTGRES_HOST=localhost` when running the app on your machine; Compose sets
it to the `db` service name for the container.

Passwords are stored with Argon2id, which generates and stores a unique random
salt as part of each encoded password hash. Existing bcrypt-only accounts need
a password reset before this version can authenticate them.

Access tokens expire after 15 minutes by default; refresh tokens expire after
10 days. Override these defaults with `JWT__ACCESS_TOKEN_EXPIRE_MINUTES` and
`JWT__REFRESH_TOKEN_EXPIRE_MINUTES`. Keep access tokens short-lived so a stolen
token has a limited useful lifetime. The current refresh-token flow issues a
replacement token but does not persist refresh sessions or revoke previously
issued tokens, so clients should not treat refresh tokens as one-time tokens.

Argon2 hashing and verification run in Starlette's worker thread pool so the
CPU and memory-intensive work does not block the async event loop. The defaults
are 2 iterations, 19,456 KiB of memory, and 1 lane. Tune these values on the
target deployment hardware while checking both hash latency and peak memory
under concurrent sign-ins. The `PASSWORD__ARGON2_*` variables configure the
cost; increasing memory or parallelism raises resource use per concurrent
operation. Existing password hashes retain their encoded Argon2 parameters and
continue to verify after changing these defaults.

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

## Run tests

Tests need a PostgreSQL database and a database role with permission to create
and drop databases. Set the `POSTGRES_*` settings to a dedicated test PostgreSQL
instance; the test fixtures create a temporary database with a `_TEST` suffix
and remove it after the session. For the included Compose database, first create
`.env` from the example above and start PostgreSQL:

```shell
docker compose up -d db
```

Then run:

```shell
poetry run pytest --cov=api --cov=core --cov=db --cov-report=term-missing --cov-report=xml
```

GitHub Actions runs pytest with coverage and Ruff checks on branch pushes, pull
requests, and tags. Pushes to `main` also run Alembic consistency checks and
build the container. Version tags run those checks, build the container,
generate SBOMs, and create a release. These jobs wait for the reusable tests
workflow to pass. Coverage is retained as a workflow artifact.

## Create a GitHub release

Push a version tag to run the full CI checks, build the container, and generate
CycloneDX SBOMs for the Poetry dependency lockfile and the built container
image. The workflow stores the SBOMs as CI artifacts and creates a GitHub
Release with both SBOM files and their SHA-256 checksums attached. Release
creation runs only for tags that start with `v` and only after all CI jobs pass.

```shell
git tag v0.2.0
git push origin v0.2.0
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

Run the complete stack in containers. Compose sets `POSTGRES_HOST=db` for the
app container; the settings construct the async database URL from the
`POSTGRES_*` values.

```shell
docker compose up -d --build
```

### Production

* Build image
```shell
docker build -t fastapi-project -f docker/Dockerfile .
```

* (Optional) Run container. Set `POSTGRES_HOST` in `.env` to the database
  hostname reachable from the container; `localhost` refers to the container
  itself.
```shell
docker run --rm -it --env-file .env -p 8080:8080 --name fastapi-project fastapi-project
```
