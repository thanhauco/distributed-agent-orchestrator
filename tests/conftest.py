import pytest
import asyncio
from src.core.models import Agent, AgentType

@pytest.fixture
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def mock_agent():
    return Agent(
        name="test-agent",
        type=AgentType.WORKER,
        capabilities=["http"]
    )
