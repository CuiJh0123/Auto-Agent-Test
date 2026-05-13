from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sdd_agent.core.context import TestRunContext


class BaseAgent(ABC):
    name: str
    description: str
    input_schema: dict
    output_schema: dict

    @abstractmethod
    def run(self, context: "TestRunContext") -> dict:
        ...
