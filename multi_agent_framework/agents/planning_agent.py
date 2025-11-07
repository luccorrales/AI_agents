"""
PlanningAgent - Breaks down tasks into structured plans
"""
import logging
import time
from agents.base_agent import BaseAgent
from schemas.task_schema import TaskRequest, TaskResult

logger = logging.getLogger(__name__)


class PlanningAgent(BaseAgent):
    """Agent that creates and validates structured task plans"""

    async def process_input(self, task: TaskRequest) -> TaskResult:
        logger.info(f"{self.name} received task: {task.task_type}")

        # Check task type
        if task.task_type != "plan":
            return TaskResult(
                agent_id=self.id,
                success=False,
                data={},
                error=f"PlanningAgent cannot handle task type '{task.task_type}'"
            )

        goal = task.payload.get("goal")
        if not goal:
            return TaskResult(
                agent_id=self.id,
                success=False,
                data={},
                error="Missing 'goal' in payload"
            )

        start_time = time.time()

        # Step 1: Generate initial plan text from model
        plan_prompt = (
            f"You are an expert planner. Given the following goal, "
            f"create a step-by-step plan in bullet form.\n\n"
            f"Goal: {goal}\n"
        )
        plan_text = await self.respond_with_model(plan_prompt)

        # Step 2: Validate plan
        validation_prompt = (
            f"Evaluate this plan for completeness and clarity:\n{plan_text}\n"
            f"Suggest improvements if necessary."
        )
        validation = await self.respond_with_model(validation_prompt)

        # Step 3: Convert each bullet into a TaskRequest for execution
        subtasks = []
        for i, line in enumerate(plan_text.strip().split("\n")):
            line = line.strip()
            if line:
                subtask = TaskRequest(
                    sender=self.id,
                    receiver="auto",  # let AgentManager choose the agent
                    task_type="research",  # assume research tasks for demo
                    payload={"query": line}
                )
                subtasks.append(subtask)

        execution_time = time.time() - start_time

        # Step 4: Return TaskResult containing the structured plan
        result = TaskResult(
            agent_id=self.id,
            success=True,
            data={
                "plan": subtasks,  # list of TaskRequest objects
                "validation": validation.strip(),
                "task_count": len(subtasks)
            },
            execution_time=execution_time
        )

        # Step 5: Update agent state
        await self.update_state({"last_plan": plan_text})

        return result
