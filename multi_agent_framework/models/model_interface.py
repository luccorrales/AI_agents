"""
Model Interface - Abstract base for all language model integrations
"""
from abc import ABC, abstractmethod


class ModelInterface(ABC):
    """Interface that all LLM backends must implement"""

    name: str
    version: str = "unknown"

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """
        Generate a text response asynchronously.

        Args:
            prompt: Input text or instruction.
        Returns:
            Generated output text.
        """
        pass

    def __repr__(self):
        return f"<ModelInterface name={self.name}>"
