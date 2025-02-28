import asyncio
from datetime import datetime, UTC, timedelta
from typing import Dict, List, Optional

from ..core.logging import logger
from ..core.models import Agent, AgentStatus


class DiscoveryService:
    """
    Manages the registry of active agents and monitors their health via heartbeats.
    Uses an in-memory registry (can be backed by Redis in Phase 5 for persistence).
    """

    def __init__(self, agent_timeout: int = 30):
        self._registry: Dict[str, Agent] = {}
        self._agent_timeout = agent_timeout
        self._lock = asyncio.Lock()

    async def register_agent(self, agent: Agent) -> None:
        """Register or update an agent in the system."""
        async with self._lock:
            agent.status = AgentStatus.READY
            agent.update_heartbeat()
            self._registry[str(agent.id)] = agent
            logger.info(f"Agent registered: {agent.name} ({agent.id})")

    async def update_heartbeat(self, agent_id: str) -> None:
        """Update the last seen timestamp for an agent."""
        async with self._lock:
            if agent_id in self._registry:
                self._registry[agent_id].update_heartbeat()
                self._registry[agent_id].status = AgentStatus.READY
            else:
                logger.debug(f"Received heartbeat for unknown agent: {agent_id}")

    async def get_active_agents(self, capability: Optional[str] = None) -> List[Agent]:
        """Return a list of agents that are currently healthy and READY."""
        async with self._lock:
            now = datetime.now(UTC)
            active = []
            
            for agent in self._registry.values():
                # Check if agent is timed out
                if agent.last_heartbeat and (now - agent.last_heartbeat) < timedelta(seconds=self._agent_timeout):
                    if agent.status == AgentStatus.READY:
                        if not capability or any(c.name == capability for c in agent.capabilities):
                            active.append(agent)
                else:
                    if agent.status != AgentStatus.FAILED:
                        logger.warning(f"Agent {agent.name} ({agent.id}) timed out. Marking as FAILED.")
                        agent.status = AgentStatus.FAILED

            return active

    async def prune_dead_agents(self) -> None:
        """Background task to remove agents that have been inactive for a long time."""
        while True:
            async with self._lock:
                now = datetime.now(UTC)
                dead_threshold = self._agent_timeout * 2
                
                # Create a list of IDs to remove to avoid mutation during iteration
                to_remove = [
                    aid for aid, agent in self._registry.items()
                    if agent.last_heartbeat and (now - agent.last_heartbeat) > timedelta(seconds=dead_threshold)
                ]
                
                for aid in to_remove:
                    logger.info(f"Removing dead agent from registry: {aid}")
                    del self._registry[aid]

            await asyncio.sleep(self._agent_timeout)
