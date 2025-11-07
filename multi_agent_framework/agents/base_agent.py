"""
Base Agent - Abstract foundation for all agent types
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import asyncio
import logging

from models.model_interface import ModelInterface
from tools.tool_interface import ToolInterface
from schemas.task_schema import TaskRequest, TaskResult, AgentState

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the framework.

    All agents must implement process_input() to handle incoming tasks.
    Provides common functionality for tool selection, execution, and state management.
    """

    def __init__(
            self,
            agent_id: str,
            name: str,
            model: ModelInterface,
            tools: Optional[List[ToolInterface]] = None
    ):
        self.id = agent_id
        self.name = name
        self.model = model
        self.tools = tools or []
        self.state = AgentState()

        logger.info(f"Initialized {self.__class__.__name__}: {name} (ID: {agent_id})")

    @abstractmethod
    async def process_input(self, task: TaskRequest) -> TaskResult:
        """
        Main entry point for agent task processing.
        Must be implemented by all concrete agent classes.

        Args:
            task: Validated TaskRequest containing the work to be done

        Returns:
            TaskResult with success status and output data
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement process_input()"
        )

    async def choose_tool(self, task: TaskRequest) -> Optional[ToolInterface]:
        """
        Intelligently select which tool (if any) to use for this task.

        Default implementation uses simple keyword matching.
        Override for more sophisticated tool selection logic.
        """
        task_text = f"{task.task_type} {str(task.payload)}".lower()

        for tool in self.tools:
            if tool.name.lower() in task_text:
                logger.debug(f"Selected tool: {tool.name} for task: {task.task_type}")
                return tool

        return None

    async def execute_tool(self, tool: ToolInterface, input_data: str) -> str:
        """
        Execute a tool asynchronously with error handling.

        Args:
            tool: The tool to execute
            input_data: Input string for the tool

        Returns:
            Tool output as string
        """
        try:
            logger.debug(f"Executing tool: {tool.name}")
            result = await tool.execute(input_data)
            logger.debug(f"Tool {tool.name} completed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool execution failed: {tool.name} - {str(e)}")
            return f"Error executing {tool.name}: {str(e)}"

    async def respond_with_model(self, prompt: str) -> str:
        """
        Get a response from the underlying LLM model.

        Args:
            prompt: The prompt to send to the model

        Returns:
            Model's generated response
        """
        try:
            logger.debug(f"Calling model: {self.model.name}")
            response = await self.model.generate(prompt)
            return response
        except Exception as e:
            logger.error(f"Model generation failed: {str(e)}")
            return f"Error generating response: {str(e)}"

    async def update_state(self, new_data: Dict[str, Any]) -> None:
        """
        Update agent's internal state with new information.

        Args:
            new_data: Dictionary of state updates
        """
        self.state.context.update(new_data)
        logger.debug(f"Updated state for agent {self.id}")

    def get_tool_by_name(self, tool_name: str) -> Optional[ToolInterface]:
        """Find a tool by its name"""
        for tool in self.tools:
            if tool.name.lower() == tool_name.lower():
                return tool
        return None

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id} name={self.name}>"