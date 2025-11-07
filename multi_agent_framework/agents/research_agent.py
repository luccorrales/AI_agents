"""
Research Agent
==============

Specialized agent for conducting research tasks.
"""

import asyncio
import logging
from typing import Optional, List
from .base_agent import BaseAgent
from models.model_interface import ModelInterface
from tools.tool_interface import ToolInterface
from schemas.task_schema import TaskRequest, TaskResult

logger = logging.getLogger(__name__)

class ResearchAgent(BaseAgent):
    """
    Agent specialized in research tasks.
    """

    def __init__(
        self,
        agent_id: str,
        name: str,
        model: ModelInterface,
        tools: Optional[List[ToolInterface]] = None,
        max_depth: int = 3,
        **kwargs
    ):
        super().__init__(agent_id, name, model, tools, **kwargs)
        self.max_depth = max_depth
        logger.info(f"ResearchAgent max_depth set to {self.max_depth}")

    async def process_input(self, task: TaskRequest) -> TaskResult:
        """
        Process a research task.

        Args:
            task: TaskRequest containing a research query

        Returns:
            TaskResult with summary
        """
        if task.task_type.lower() != "research":
            return TaskResult(
                agent_id=self.id,
                success=False,
                data={},
                error=f"ResearchAgent cannot handle task type '{task.task_type}'"
            )

        query = task.payload.get("query")
        if not query:
            return TaskResult(
                agent_id=self.id,
                success=False,
                data={},
                error="Missing 'query' in task payload"
            )

        # Simulate research by calling the model
        prompt = f"Conduct research and summarize: {query}"
        summary = await self.respond_with_model(prompt)

        return TaskResult(
            agent_id=self.id,
            success=True,
            data={"summary": summary},
            execution_time=0.1  # Example execution time
        )
