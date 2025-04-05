from typing import Any, Optional, Dict
import json
import asyncio
from redis.asyncio import Redis
from ..core.logging import logger
from ..core.config import settings

class StateStore:
    def __init__(self):
        self.redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def get(self, key: str) -> Optional[Any]:
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    async def set(self, key: str, value: Any, ttl: int = None) -> None:
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self.redis.set(key, value, ex=ttl)

    async def delete(self, key: str) -> None:
        await self.redis.delete(key)

class DistributedLock:
    def __init__(self, key: str, ttl_ms: int = 5000):
        self.redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.key = f"lock:{key}"
        self.ttl_ms = ttl_ms
        self.lock_value = None

    async def acquire(self) -> bool:
        # Simple lock implementation with NX (Not Exists) and PX (Expiry in ms)
        self.lock_value = "locked"  # In real implementation use uuid
        result = await self.redis.set(self.key, self.lock_value, nx=True, px=self.ttl_ms)
        return result is True

    async def release(self) -> None:
        current_value = await self.redis.get(self.key)
        if current_value == self.lock_value:
            await self.redis.delete(self.key)

    async def __aenter__(self):
        acquired = await self.acquire()
        if not acquired:
            raise Exception(f"Could not acquire lock for {self.key}")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.release()
