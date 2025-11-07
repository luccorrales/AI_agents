"""
ExecutionAgent - Uses tools or APIs to perform concrete actions
"""
import logging
from base_agent import BaseAgent
from schemas.task_schema import TaskRequest, TaskResult

logger = logging.getLogger(__name__)


class ExecutionAgent(BaseAgent):
    """Executes specific tasks using available tools"""

    async def process_input(self, task: TaskRequest) -> TaskResult:
        logger.info(f"{self.name} executing task: {task.task_type}")

        tool = await self.choose_tool(task)
        output = ""

        if tool:
            logger.debug(f"Executing tool {tool.name} for {task.task_type}")
            output = await self.execute_tool(tool, str(task.payload))
        else:
            logger.warning(f"No tool found for {task.task_type}; delegating to model.")
            output = await self.respond_with_model(
                f"Perform this task using reasoning only:\n{task.payload}"
            )

        result = TaskResult(
            agent_id=self.id,
            success=True,
            data={"output": output},
        )

        await self.update_state({"last_execution": output})
        return result
