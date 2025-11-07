"""
Calculator Tool
===============

Simple async tool for evaluating arithmetic expressions.
"""

import logging
from .tool_interface import ToolInterface

logger = logging.getLogger(__name__)

class CalculatorTool(ToolInterface):
    """
    Evaluates arithmetic expressions safely.
    """

    def __init__(self):
        super().__init__(name="Calculator", description="Evaluates arithmetic expressions.")

    async def execute(self, input_data: str) -> str:
        """
        Evaluate the input arithmetic expression.

        Args:
            input_data: String containing arithmetic expression

        Returns:
            Result as string
        """
        try:
            # Very basic safe evaluation
            allowed_chars = "0123456789+-*/(). "
            if not all(c in allowed_chars for c in input_data):
                return "Error: Invalid characters in expression"

            result = eval(input_data)
            return str(result)
        except Exception as e:
            logger.error(f"CalculatorTool error: {e}")
            return f"Error: {str(e)}"
