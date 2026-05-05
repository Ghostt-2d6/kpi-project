from typing import Callable, Dict, List, Any

class EventEmitter:
    def __init__(self):
        self._events: Dict[str, List[Callable]] = {}

    def on(self, event_name: str, listener: Callable):
        if event_name not in self._events:
            self._events[event_name] = []
        self._events[event_name].append(listener)

    def emit(self, event_name: str, *args, **kwargs):
        if event_name in self._events:
            for listener in self._events[event_name]:
                listener(*args, **kwargs)