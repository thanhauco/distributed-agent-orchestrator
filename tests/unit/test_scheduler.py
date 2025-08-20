import pytest
from src.scheduler.task_queue import TaskQueue
from src.core.models import Task


class TestTaskQueue:
    def test_push_and_pop(self):
        queue = TaskQueue()
        task_low = Task(name="low", type="test", priority=1)
        task_high = Task(name="high", type="test", priority=10)

        queue.push(task_low)
        queue.push(task_high)

        # Higher priority should come out first
        popped = queue.pop()
        assert popped.name == "high"

        popped = queue.pop()
        assert popped.name == "low"

    def test_peek(self):
        queue = TaskQueue()
        task = Task(name="peek-test", type="test", priority=5)
        queue.push(task)

        peeked = queue.peek()
        assert peeked.name == "peek-test"
        assert len(queue) == 1  # Still in queue

    def test_is_empty(self):
        queue = TaskQueue()
        assert queue.is_empty()
        queue.push(Task(name="t", type="t"))
        assert not queue.is_empty()
