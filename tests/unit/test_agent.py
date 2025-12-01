import pytest
from src.core.models import AgentStatus

@pytest.mark.asyncio
async def test_agent_initialization(mock_agent):
    assert mock_agent.name == "test-agent"
    assert mock_agent.status == AgentStatus.REGISTERED
    assert "http" in mock_agent.capabilities

@pytest.mark.asyncio
async def test_agent_status_transition(mock_agent):
    mock_agent.status = AgentStatus.RUNNING
    assert mock_agent.status == AgentStatus.RUNNING
