import asyncio
import functools
import time
from enum import StrEnum
from typing import Any, Callable, Optional, TypeVar

from ..core.logging import logger

T = TypeVar("T")


class CircuitState(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """
    Protects external calls from cascading failures.
    Transitions: CLOSED -> OPEN (after threshold failures) -> HALF_OPEN (after recovery timeout) -> CLOSED (on success).
    """

    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 30.0, half_open_max_calls: int = 1):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls

        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._last_failure_time: Optional[float] = None
        self._half_open_calls = 0

    @property
    def state(self) -> CircuitState:
        return self._state

    async def call(self, func: Callable[..., Any], *args, **kwargs) -> Any:
        """Execute a function through the circuit breaker."""
        if self._state == CircuitState.OPEN:
            if time.monotonic() - (self._last_failure_time or 0) > self.recovery_timeout:
                logger.info("Circuit entering HALF_OPEN state.")
                self._state = CircuitState.HALF_OPEN
                self._half_open_calls = 0
            else:
                raise RuntimeError("Circuit is OPEN. Request blocked.")

        if self._state == CircuitState.HALF_OPEN and self._half_open_calls >= self.half_open_max_calls:
            raise RuntimeError("Circuit is HALF_OPEN. Max test calls reached.")

        try:
            if self._state == CircuitState.HALF_OPEN:
                self._half_open_calls += 1

            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)

            # Success resets the circuit
            if self._state == CircuitState.HALF_OPEN:
                logger.info("Circuit recovered. Transitioning to CLOSED.")
            self._reset()
            return result

        except Exception as e:
            self._record_failure()
            raise e

    def _record_failure(self) -> None:
        self._failure_count += 1
        self._last_failure_time = time.monotonic()
        if self._failure_count >= self.failure_threshold:
            logger.warning(f"Circuit OPENED after {self._failure_count} failures.")
            self._state = CircuitState.OPEN

    def _reset(self) -> None:
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._last_failure_time = None
        self._half_open_calls = 0


def retry(
    attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator for async functions to automatically retry on failure
    with exponential backoff.
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            current_delay = delay
            last_exception = None
            for attempt in range(1, attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == attempts:
                        logger.error(f"Retry failed after {attempts} attempts: {e}")
                        raise
                    logger.warning(f"Attempt {attempt}/{attempts} failed: {e}. Retrying in {current_delay:.2f}s...")
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff
            raise last_exception
        return wrapper
    return decorator
