import random
from enum import StrEnum
from typing import List, Optional

from ..core.logging import logger
from ..core.models import Agent


class LoadBalancingStrategy(StrEnum):
    ROUND_ROBIN = "round_robin"
    RANDOM = "random"
    WEIGHTED = "weighted"
    LEAST_LOADED = "least_loaded"


class LoadBalancer:
    """
    Selects agents based on configurable load balancing strategies.
    """

    def __init__(self, strategy: LoadBalancingStrategy = LoadBalancingStrategy.WEIGHTED):
        self.strategy = strategy
        self._rr_index = 0

    def select_agent(self, agents: List[Agent], capability: Optional[str] = None) -> Optional[Agent]:
        """Select an appropriate agent from the pool based on the current strategy."""
        if not agents:
            logger.warning("No agents available for selection.")
            return None

        # Filter by capability if specified
        candidates = agents
        if capability:
            candidates = [a for a in agents if any(c.name == capability for c in a.capabilities)]
            if not candidates:
                logger.warning(f"No agents with capability '{capability}' found.")
                return None

        if self.strategy == LoadBalancingStrategy.RANDOM:
            return random.choice(candidates)

        elif self.strategy == LoadBalancingStrategy.ROUND_ROBIN:
            agent = candidates[self._rr_index % len(candidates)]
            self._rr_index += 1
            return agent

        elif self.strategy == LoadBalancingStrategy.WEIGHTED:
            # Higher weight agents have better chances
            # For simplicity, use version string as a proxy for weight (demo)
            weights = [int(a.version.split('.')[0]) + 1 for a in candidates]
            return random.choices(candidates, weights=weights, k=1)[0]

        elif self.strategy == LoadBalancingStrategy.LEAST_LOADED:
            # In a real system, this would query agent load metrics
            # For now, randomly select to simulate
            return random.choice(candidates)

        return candidates[0]
