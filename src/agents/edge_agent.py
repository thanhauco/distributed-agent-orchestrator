from .base import BaseAgent
from ..core.models import Task
from ..core.logging import logger
from typing import Any
import asyncio
import random

class EdgeAgent(BaseAgent):
    async def execute_task(self, task: Task) -> Any:
        """Simulate processing a task on an edge/IoT device."""
        action = task.payload.get("action", "read_sensor")
        
        if action == "read_sensor":
            sensor_type = task.payload.get("sensor", "temperature")
            logger.info(f"Edge Agent {self.config.id} reading sensor: {sensor_type}")
            
            # Simulate sensor reading
            await asyncio.sleep(0.5)
            return {
                "sensor": sensor_type,
                "value": round(random.uniform(20.0, 30.0), 2),
                "unit": "celsius" if sensor_type == "temperature" else "unit"
            }
            
        return {"status": "unsupported_action", "action": action}
