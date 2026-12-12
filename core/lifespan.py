from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.db import engine
from core.settings import settings
from api.services.redis_service import RedisService


@asynccontextmanager
async def lifespan(app: "FastAPI"):
    """
    Lifespan context manager for FastAPI application.
    Useful for initializing and cleaning up resources.
    """
    redis = RedisService(settings.redis_url)
    app.state.redis = redis
    try:
        await redis.ping()
        yield
    finally:
        await redis.close()
        await engine.dispose()
