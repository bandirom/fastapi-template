from collections.abc import Awaitable, Callable

from fastapi import Request
from redis.exceptions import RedisError

from api.errors import AppException, ErrorCode
from api.services.dependencies.redis import RedisDep


def enforce_auth_rate_limit(
    action: str,
    limit: int,
    window_seconds: int = 60,
) -> Callable[..., Awaitable[None]]:
    async def rate_limit_dependency(request: Request, redis: RedisDep) -> None:
        host = request.client.host if request.client else "unknown"
        key = f"rate-limit:auth:{action}:{host}"
        try:
            count = await redis.increment_with_expiry(key, window_seconds)
        except RedisError as exc:
            raise AppException(ErrorCode.SERVICE_UNAVAILABLE) from exc
        if count > limit:
            raise AppException(ErrorCode.RATE_LIMITED)

    return rate_limit_dependency
