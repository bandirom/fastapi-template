ARG PYTHON_VERSION=3.14

FROM python:${PYTHON_VERSION}-alpine AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

RUN apk add --no-cache --virtual .build-deps gcc musl-dev libffi-dev && \
    python -m pip install --no-cache-dir poetry && \
    python -m venv "$VIRTUAL_ENV"

COPY pyproject.toml poetry.lock ./

RUN poetry install --extras prod


FROM python:${PYTHON_VERSION}-alpine
ARG PYTHON_VERSION

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

ARG GID=1000
ARG UID=1000
ARG USER=fastapi

RUN apk add --no-cache libffi && \
    addgroup -g $GID -S $USER && \
    adduser -S $USER -G $USER --uid "$UID"

COPY --from=builder /opt/venv /opt/venv

COPY . .

RUN chmod +x /app/docker/docker-entrypoint.sh

EXPOSE 8080

USER $USER

ENTRYPOINT ["/app/docker/docker-entrypoint.sh"]

CMD ["gunicorn", "-c", "core/gunicorn_conf.py", "main:app"]
