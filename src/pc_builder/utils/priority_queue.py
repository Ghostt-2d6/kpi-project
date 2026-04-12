from typing import Any, Tuple, List

class BiDirectionalPriorityQueue:
    def __init__(self):
        self._queue: List[Tuple[int, Any]] = []

    def push(self, priority: int, item: Any):
        self._queue.append((priority, item))
        self._queue.sort(key=lambda x: x[0])

    def pop_highest(self) -> Any:
        if not self._queue:
            return None
        return self._queue.pop(0)[1]

    def pop_lowest(self) -> Any:
        if not self._queue:
            return None
        return self._queue.pop(-1)[1]

    def is_empty(self) -> bool:
        return len(self._queue) == 0