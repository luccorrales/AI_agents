"""
Tool Interface
==============

Abstract base class for all tools used by agents.
"""

from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class ToolInterface(ABC):
    """
    Base interface for all tools.
    """

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        logger.info(f"Tool initialized: {self.name}")

    @abstractmethod
    async def execute(self, input_data: str) -> str:
        """
        Execute the tool asynchronously.

        Args:
            input_data: Input string for the tool

        Returns:
            Output string
        """
        raise NotImplementedError("Tool must implement execute()")
