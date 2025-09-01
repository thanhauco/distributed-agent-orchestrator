"""
Main entry point for running the Distributed Agent Orchestration System demo.
This script demonstrates the full system with mock data and real scenarios.
"""

import asyncio
import random
from datetime import datetime, UTC
from uuid import uuid4

from src.agents.ai_agent import AIAgent
from src.agents.worker_agent import WorkerAgent
from src.agents.edge_agent import EdgeAgent
from src.broker.redis_broker import RedisBroker
from src.core.config import settings
from src.core.discovery import DiscoveryService
from src.core.models import Agent, AgentType, AgentCapability, Task
from src.scheduler.scheduler import Scheduler
from src.state.state_store import StateStore
from src.observability.metrics import MetricsService


async def create_mock_agents(broker: RedisBroker, discovery: DiscoveryService):
    """Create and register mock agents of different types."""
    agents = []
    
    # AI Agents for LLM tasks
    for i in range(2):
        config = Agent(
            id=uuid4(),
            name=f"AI-Agent-{i+1:02d}",
            type=AgentType.AI,
            capabilities=[
                AgentCapability(name="llm", version="1.0.0"),
                AgentCapability(name="embedding", version="1.0.0"),
            ]
        )
        agent = AIAgent(agent_config=config, broker=broker)
        await discovery.register_agent(config)
        agents.append(agent)
        print(f"✓ Registered {config.name}")

    # Worker Agents for general tasks
    for i in range(3):
        config = Agent(
            id=uuid4(),
            name=f"Worker-{i+1:02d}",
            type=AgentType.WORKER,
            capabilities=[
                AgentCapability(name="http_request", version="1.0.0"),
                AgentCapability(name="transformation", version="1.0.0"),
            ]
        )
        agent = WorkerAgent(agent_config=config, broker=broker)
        await discovery.register_agent(config)
        agents.append(agent)
        print(f"✓ Registered {config.name}")

    # Edge Agents for IoT
    for i in range(2):
        config = Agent(
            id=uuid4(),
            name=f"Edge-Device-{i+1:02d}",
            type=AgentType.EDGE,
            capabilities=[
                AgentCapability(name="sensor_read", version="1.0.0"),
            ]
        )
        agent = EdgeAgent(agent_config=config, broker=broker)
        await discovery.register_agent(config)
        agents.append(agent)
        print(f"✓ Registered {config.name}")

    return agents


async def create_sample_tasks(scheduler: Scheduler):
    """Submit sample tasks demonstrating different scenarios."""
    tasks = [
        # High priority AI task
        Task(
            name="Analyze Customer Feedback",
            type="llm_analysis",
            priority=90,
            payload={
                "prompt": "Analyze the following customer feedback and extract sentiment...",
                "required_capability": "llm"
            }
        ),
        # Normal priority worker tasks
        Task(
            name="Fetch Weather Data",
            type="http_request",
            priority=50,
            payload={
                "url": "https://api.weather.example.com/current",
                "method": "GET"
            }
        ),
        Task(
            name="Process Sales Report",
            type="transformation",
            priority=60,
            payload={
                "input_format": "csv",
                "output_format": "json",
                "data": "sample,data,here"
            }
        ),
        # Low priority edge tasks
        Task(
            name="Read Temperature Sensor",
            type="sensor_read",
            priority=20,
            payload={
                "sensor": "temperature",
                "location": "warehouse-a1"
            }
        ),
        # Task with dependencies
        Task(
            name="Generate Summary Report",
            type="llm_analysis",
            priority=80,
            payload={
                "prompt": "Generate a summary report from the processed data",
                "required_capability": "llm"
            }
        ),
    ]

    print("\n📝 Submitting sample tasks:")
    for task in tasks:
        await scheduler.submit_task(task)
        print(f"  → {task.name} (priority={task.priority})")

    return tasks


async def demo_state_operations(state_store: StateStore):
    """Demonstrate state store operations."""
    print("\n🗄️ State Store Operations:")
    
    await state_store.set("demo:counter", 0)
    print("  → Set counter to 0")
    
    value = await state_store.get("demo:counter")
    print(f"  → Get counter: {value}")
    
    await state_store.set("demo:session", {"user": "demo", "active": True}, ttl=60)
    print("  → Set session with 60s TTL")
    
    exists = await state_store.exists("demo:session")
    print(f"  → Session exists: {exists}")


async def main():
    print("=" * 60)
    print("🚀 Distributed Agent Orchestration System - Demo")
    print("=" * 60)

    # Initialize infrastructure
    broker = RedisBroker(url=str(settings.REDIS_URL))
    discovery = DiscoveryService(agent_timeout=settings.AGENT_TIMEOUT)
    scheduler = Scheduler(broker=broker, discovery=discovery)
    state_store = StateStore()
    metrics = MetricsService(port=9090)

    try:
        # Connect to Redis
        print("\n📡 Connecting to infrastructure...")
        await broker.connect()
        await state_store.connect()
        print("  ✓ Redis connected")

        # Start metrics server
        metrics.start()
        print("  ✓ Metrics server started on :9090")

        # Register agents
        print("\n🤖 Registering agents...")
        agents = await create_mock_agents(broker, discovery)
        print(f"  ✓ {len(agents)} agents registered")

        # Show active agents
        active = await discovery.get_active_agents()
        print(f"\n📊 Active agents: {len(active)}")
        for agent in active:
            print(f"  - {agent.name} ({agent.type.value})")

        # Submit tasks
        tasks = await create_sample_tasks(scheduler)

        # Demo state operations
        await demo_state_operations(state_store)

        # Keep running for demo
        print("\n⏳ System running. Press Ctrl+C to stop...")
        print("   → REST API: http://localhost:8000")
        print("   → Metrics:  http://localhost:9090/metrics")
        
        # Start scheduler loop (would run indefinitely in production)
        await scheduler.start()
        
        # Simulate running for a bit
        await asyncio.sleep(5)
        
        print("\n✅ Demo complete!")

    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        await scheduler.stop()
        await state_store.disconnect()
        await broker.disconnect()
        print("👋 Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
