import json
from typing import Any, Dict, Optional

from redis.asyncio import Redis

from ..core.config import settings
from ..core.logging import logger


class StateStore:
    """
    Redis-backed distributed state store for key-value persistence.
    Supports TTL and JSON serialization.
    """

    def __init__(self, url: Optional[str] = None, prefix: str = "state"):
        self.url = url or str(settings.REDIS_URL)
        self.prefix = prefix
        self._client: Optional[Redis] = None

    async def connect(self) -> None:
        if self._client:
            return
        self._client = Redis.from_url(self.url, decode_responses=True)
        await self._client.ping()
        logger.info(f"StateStore connected to {self.url}")

    async def disconnect(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None

    def _key(self, key: str) -> str:
        return f"{self.prefix}:{key}"

    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set a value in the store with optional TTL in seconds."""
        if not self._client:
            raise ConnectionError("StateStore not connected")
        payload = json.dumps(value)
        if ttl:
            await self._client.setex(self._key(key), ttl, payload)
        else:
            await self._client.set(self._key(key), payload)

    async def get(self, key: str) -> Optional[Any]:
        """Get a value from the store."""
        if not self._client:
            raise ConnectionError("StateStore not connected")
        raw = await self._client.get(self._key(key))
        return json.loads(raw) if raw else None

    async def delete(self, key: str) -> None:
        """Delete a key from the store."""
        if not self._client:
            raise ConnectionError("StateStore not connected")
        await self._client.delete(self._key(key))

    async def exists(self, key: str) -> bool:
        """Check if a key exists."""
        if not self._client:
            raise ConnectionError("StateStore not connected")
        return await self._client.exists(self._key(key)) > 0


class DistributedLock:
    """
    Redis-based distributed lock using SETNX for mutual exclusion.
    """

    def __init__(self, state_store: StateStore, lock_name: str, ttl: int = 30):
        self.store = state_store
        self.lock_name = lock_name
        self.ttl = ttl
        self._acquired = False

    async def acquire(self) -> bool:
        """Attempt to acquire the lock. Returns True if successful."""
        if not self.store._client:
            raise ConnectionError("StateStore not connected")
        result = await self.store._client.set(
            f"lock:{self.lock_name}",
            "1",
            nx=True,
            ex=self.ttl
        )
        self._acquired = result is not None
        if self._acquired:
            logger.debug(f"Lock '{self.lock_name}' acquired.")
        return self._acquired

    async def release(self) -> None:
        """Release the lock if held."""
        if self._acquired and self.store._client:
            await self.store._client.delete(f"lock:{self.lock_name}")
            self._acquired = False
            logger.debug(f"Lock '{self.lock_name}' released.")

    async def __aenter__(self):
        await self.acquire()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.release()
