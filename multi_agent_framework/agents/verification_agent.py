"""
VerificationAgent - Validates answers and logic from other agents
"""
import logging
from agents.base_agent import BaseAgent
from schemas.task_schema import TaskRequest, TaskResult

logger = logging.getLogger(__name__)


class VerificationAgent(BaseAgent):
    """Agent that fact-checks and validates results"""

    async def process_input(self, task: TaskRequest) -> TaskResult:
        logger.info(f"{self.name} verifying task: {task.task_type}")

        content_to_verify = task.payload.get("answer", "")
        context = task.payload.get("context", "")

        prompt = (
            "You are a meticulous verifier.\n"
            "Task: Check the following answer for factual accuracy and logic errors.\n\n"
            f"Answer:\n{content_to_verify}\n\n"
            f"Context:\n{context}\n\n"
            "Respond with either:\n"
            "- 'VERIFIED' followed by reasoning, if correct.\n"
            "- 'CORRECTED ANSWER:' followed by the improved version."
        )

        verification = await self.respond_with_model(prompt)

        result = TaskResult(
            agent_id=self.id,
            success=True,
            data={"verification": verification},
        )

        await self.update_state({"last_verification": verification})
        return result
