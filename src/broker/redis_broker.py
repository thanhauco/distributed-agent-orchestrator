from .base import MessageBroker
from typing import Any, Dict, Callable, Awaitable
import json
import asyncio

class RedisBroker(MessageBroker):
    def __init__(self, url: str):
        self.url = url
        self.connected = False
        self._subscriptions: Dict[str, list] = {}

    async def connect(self) -> None:
        # Simulate connection
        await asyncio.sleep(0.1)
        self.connected = True
        print(f"Connected to Redis at {self.url}")

    async def disconnect(self) -> None:
        self.connected = False
        print("Disconnected from Redis")

    async def publish(self, topic: str, message: Dict[str, Any]) -> None:
        if not self.connected:
            raise ConnectionError("Not connected to Redis")
        # In a real implementation, this would use redis.publish
        print(f"Publishing to {topic}: {message}")
        if topic in self._subscriptions:
            for callback in self._subscriptions[topic]:
                asyncio.create_task(callback(message))

    async def subscribe(self, topic: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]) -> None:
        if topic not in self._subscriptions:
            self._subscriptions[topic] = []
        self._subscriptions[topic].append(callback)
        print(f"Subscribed to {topic}")
