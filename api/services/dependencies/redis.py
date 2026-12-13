from typing import Annotated

from fastapi import Depends, Request

from api.services.redis_service import RedisService


def get_redis(request: Request) -> RedisService:
    return request.app.state.redis


RedisDep = Annotated[RedisService, Depends(get_redis)]
