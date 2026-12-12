from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.db import engine


@asynccontextmanager
async def lifespan(app: "FastAPI"):
    """
    Lifespan context manager for FastAPI application.
    Useful for initializing and cleaning up resources.
    """
    try:
        yield
    finally:
        await engine.dispose()
