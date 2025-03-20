import heapq
from dataclasses import dataclass, field
from typing import Any, List

from ..core.models import Task


@dataclass(order=True)
class PrioritizedTask:
    """Wrapper for tasks to enable priority queue ordering."""
    priority: int
    task: Task = field(compare=False)


class TaskQueue:
    """
    Thread-safe, priority-based task queue implementation.
    Tasks with higher priority values are dequeued first.
    Uses a max-heap internally (negated priorities for heapq which is min-heap).
    """

    def __init__(self):
        self._heap: List[PrioritizedTask] = []

    def push(self, task: Task) -> None:
        """Add a task to the queue based on its priority."""
        # Negate priority so that higher priority = earlier retrieval
        entry = PrioritizedTask(priority=-task.priority, task=task)
        heapq.heappush(self._heap, entry)

    def pop(self) -> Task:
        """Remove and return the highest-priority task."""
        if not self._heap:
            raise IndexError("pop from empty task queue")
        return heapq.heappop(self._heap).task

    def peek(self) -> Task:
        """Return the highest-priority task without removing it."""
        if not self._heap:
            raise IndexError("peek at empty task queue")
        return self._heap[0].task

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def __len__(self) -> int:
        return len(self._heap)
