from typing import List, Optional, Dict, Any
from ..core.models import Task, Agent, AgentStatus
from ..core.logging import logger
from ..core.discovery import DiscoveryService
import asyncio
import random

class LoadBalancer:
    def __init__(self, strategy: str = "round_robin"):
        self.strategy = strategy
        self._last_index = 0

    def select_agent(self, agents: List[Agent], task: Task) -> Optional[Agent]:
        """Select an appropriate agent for the task based on the strategy."""
        if not agents:
            return None

        # Filter candidates based on capability match if needed
        # (Assuming agents define capabilities in metadata for simplicity)
        candidates = [a for a in agents if a.status == AgentStatus.READY]
        if not candidates:
            return None

        if self.strategy == "random":
            return random.choice(candidates)
        
        elif self.strategy == "round_robin":
            self._last_index = (self._last_index + 1) % len(candidates)
            return candidates[self._last_index]

        elif self.strategy == "least_loaded":
            # Start simplistically (assuming load data is in metadata, 
            # or just pick random if not available yet)
            return min(candidates, key=lambda a: a.metadata.get("current_load", 0))

        return candidates[0]  # Default fallback
