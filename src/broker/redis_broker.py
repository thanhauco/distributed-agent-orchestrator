import asyncio
import json
from typing import Any, Awaitable, Callable, Dict, List

from redis.asyncio import Redis

from ..core.logging import logger
from .base import MessageBroker


class RedisBroker(MessageBroker):
    def __init__(self, url: str):
        self.url = url
        self.client: Optional[Redis] = None
        self._pubsub: Optional[Any] = None
        self._subscriptions: Dict[str, List[Callable]] = {}
        self._listener_task: Optional[asyncio.Task] = None

    async def connect(self) -> None:
        if self.client:
            return
        self.client = Redis.from_url(self.url, decode_responses=True)
        await self.client.ping()
        logger.info(f"Connected to Redis broker at {self.url}")

    async def disconnect(self) -> None:
        if self._listener_task:
            self._listener_task.cancel()
        if self._pubsub:
            await self._pubsub.close()
        if self.client:
            await self.client.close()
        self.client = None
        logger.info("Disconnected from Redis broker")

    async def publish(self, topic: str, message: Dict[str, Any]) -> None:
        if not self.client:
            raise ConnectionError("Broker not connected")
        payload = json.dumps(message)
        await self.client.publish(topic, payload)

    async def subscribe(
        self, topic: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]
    ) -> None:
        if not self.client:
            raise ConnectionError("Broker not connected")

        if topic not in self._subscriptions:
            self._subscriptions[topic] = []
            if not self._pubsub:
                self._pubsub = self.client.pubsub()
                self._listener_task = asyncio.create_task(self._listen())
            await self._pubsub.subscribe(topic)

        self._subscriptions[topic].append(callback)
        logger.info(f"Subscribed to topic: {topic}")

    async def _listen(self) -> None:
        try:
            async for message in self._pubsub.listen():
                if message["type"] == "message":
                    topic = message["channel"]
                    data = json.loads(message["data"])
                    if topic in self._subscriptions:
                        for cb in self._subscriptions[topic]:
                            asyncio.create_task(cb(data))
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in Redis listener: {e}")
