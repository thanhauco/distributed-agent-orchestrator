import pytest
from src.core.models import Agent, AgentType, AgentStatus, Task, TaskStatus


class TestAgentModel:
    def test_agent_creation(self):
        agent = Agent(name="test-agent", type=AgentType.WORKER)
        assert agent.name == "test-agent"
        assert agent.type == AgentType.WORKER
        assert agent.status == AgentStatus.REGISTERED

    def test_agent_heartbeat_update(self):
        agent = Agent(name="test-agent", type=AgentType.AI)
        assert agent.last_heartbeat is None
        agent.update_heartbeat()
        assert agent.last_heartbeat is not None


class TestTaskModel:
    def test_task_creation(self):
        task = Task(name="test-task", type="http_request")
        assert task.name == "test-task"
        assert task.status == TaskStatus.PENDING
        assert task.priority == 0

    def test_task_is_finished(self):
        task = Task(name="task", type="test")
        assert not task.is_finished

        task.status = TaskStatus.COMPLETED
        assert task.is_finished

        task.status = TaskStatus.FAILED
        assert task.is_finished
