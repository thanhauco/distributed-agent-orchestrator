import asyncio
from typing import Callable, Optional

from ..core.discovery import DiscoveryService
from ..core.logging import logger
from ..observability.metrics import ACTIVE_AGENTS


class Autoscaler:
    """
    Monitors system load and triggers scaling actions.
    In a real K8s environment, this would interact with the HPA or KEDA.
    """

    def __init__(
        self,
        discovery: DiscoveryService,
        min_replicas: int = 1,
        max_replicas: int = 10,
        target_utilization: float = 70.0,
        scale_up_callback: Optional[Callable[[int], None]] = None,
        scale_down_callback: Optional[Callable[[int], None]] = None,
    ):
        self.discovery = discovery
        self.min_replicas = min_replicas
        self.max_replicas = max_replicas
        self.target_utilization = target_utilization
        self._scale_up = scale_up_callback or self._default_scale_up
        self._scale_down = scale_down_callback or self._default_scale_down
        self._running = False

    async def start(self) -> None:
        self._running = True
        asyncio.create_task(self._monitor_loop())
        logger.info("Autoscaler started.")

    async def stop(self) -> None:
        self._running = False
        logger.info("Autoscaler stopped.")

    async def _monitor_loop(self) -> None:
        while self._running:
            try:
                agents = await self.discovery.get_active_agents()
                current_count = len(agents)
                utilization = self._get_current_utilization()

                if utilization > self.target_utilization and current_count < self.max_replicas:
                    self._scale_up(current_count + 1)
                elif utilization < (self.target_utilization / 2) and current_count > self.min_replicas:
                    self._scale_down(current_count - 1)

                # Update metrics
                for agent in agents:
                    ACTIVE_AGENTS.labels(type=agent.type.value).set(1)

            except Exception as e:
                logger.error(f"Autoscaler loop error: {e}")

            await asyncio.sleep(15)

    def _get_current_utilization(self) -> float:
        # Placeholder: Real implementation would query Prometheus or custom metrics
        return 50.0

    def _default_scale_up(self, target: int) -> None:
        logger.info(f"SCALE UP: target replicas = {target}")

    def _default_scale_down(self, target: int) -> None:
        logger.info(f"SCALE DOWN: target replicas = {target}")
