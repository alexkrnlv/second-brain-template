"""Checker base class and registry for the Proactive Layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from event import Event


class BaseChecker(ABC):
    """Base class for all heartbeat checkers."""

    name: str = ""

    def __init__(self, config: dict[str, Any], state: dict[str, Any]):
        self.config = config
        self.state = state

    @abstractmethod
    async def check(self) -> list[Event]:
        """Run the check. Return list of new events (empty = nothing new)."""
        ...

    @abstractmethod
    def update_state(self, events: list[Event]) -> dict[str, Any]:
        """Return updated state dict for this checker after processing events."""
        ...


# Registry: name -> checker class
CHECKER_REGISTRY: dict[str, type[BaseChecker]] = {}


def register(name: str):
    """Decorator to register a checker class."""
    def decorator(cls: type[BaseChecker]):
        cls.name = name
        CHECKER_REGISTRY[name] = cls
        return cls
    return decorator
