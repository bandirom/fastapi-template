from redis.asyncio import Redis


_INCREMENT_WITH_EXPIRY = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end
return count
"""


class RedisService:
    def __init__(self, url: str):
        self._client = Redis.from_url(url, decode_responses=True)

    async def ping(self) -> bool:
        return await self._client.ping()

    async def close(self) -> None:
        await self._client.aclose()

    async def increment_with_expiry(self, key: str, expiry_seconds: int) -> int:
        return await self._client.eval(_INCREMENT_WITH_EXPIRY, 1, key, expiry_seconds)
