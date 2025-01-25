from abc import ABC, abstractmethod
from typing import Any, Awaitable, Callable, Dict, Optional

from pydantic import BaseModel


class BrokerMessage(BaseModel):
    topic: str
    data: Dict[str, Any]
    sender_id: Optional[str] = None


class MessageBroker(ABC):
    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the broker."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Close connection to the broker."""
        pass

    @abstractmethod
    async def publish(self, topic: str, message: Dict[str, Any]) -> None:
        """Publish a message to a topic."""
        pass

    @abstractmethod
    async def subscribe(
        self, topic: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]
    ) -> None:
        """Subscribe to a topic with a callback."""
        pass
