import asyncio
import random
from typing import Any, Dict

from ..core.logging import logger
from ..core.models import Task
from .base import BaseAgent


class EdgeAgent(BaseAgent):
    """
    Lightweight agent optimized for IoT/Edge devices.
    Focuses on telemetry gathering and local reactive logic.
    """

    async def execute_task(self, task: Task) -> Dict[str, Any]:
        logger.info(f"Edge Agent {self.config.name} processing edge-trigger: {task.name}")
        
        # Low latency simulation for edge execution
        await asyncio.sleep(0.05)
        
        sensor_type = task.payload.get("sensor", "temperature")
        
        # Mock telemetry reading
        reading = {
            "sensor": sensor_type,
            "value": 20 + (random.random() * 5),
            "unit": "celsius" if sensor_type == "temperature" else "unit",
            "timestamp": task.created_at.isoformat()
        }
        
        return {"telemetry": reading, "status": "stored_locally"}
