import json

import redis.asyncio as aioredis

from app.core.config import settings

_CACHE_TTL = 3600  # 1 hour


class RedisClient:
    def __init__(self) -> None:
        self._client = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )

    async def get(self, key: str) -> dict | None:
        value = await self._client.get(key)
        if value is None:
            return None
        return json.loads(value)

    async def set(self, key: str, value: dict, expire: int = _CACHE_TTL) -> None:
        await self._client.set(key, json.dumps(value), ex=expire)
