from enum import Enum
from typing import Callable, Dict, List
from loguru import logger

class WorkflowState(str, Enum):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    RUNNING = "RUNNING"
    WAITING_PERMISSION = "WAITING_PERMISSION"
    FAILED = "FAILED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class EventType(str, Enum):
    TASK_STARTED = "TASK_STARTED"
    TASK_COMPLETED = "TASK_COMPLETED"
    TASK_FAILED = "TASK_FAILED"
    STATE_CHANGED = "STATE_CHANGED"

class EventEmitter:
    """
    Handles event subscriptions and emissions across the OS.
    """
    def __init__(self):
        self._listeners: Dict[EventType, List[Callable]] = {e: [] for e in EventType}

    def on(self, event: EventType, callback: Callable):
        self._listeners[event].append(callback)

    def emit(self, event: EventType, **payload):
        logger.debug(f"[EVENT] {event.value}: {payload}")
        for listener in self._listeners[event]:
            try:
                listener(**payload)
            except Exception as e:
                logger.error(f"Error in event listener for {event.value}: {e}")

event_emitter = EventEmitter()
