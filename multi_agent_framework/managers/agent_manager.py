"""
Agent Manager
=============

Coordinates multiple agents:
- Registration
- Task routing
- Concurrent execution of subtasks with auto-routing
"""

import asyncio
import logging
from typing import Dict, List
from agents.base_agent import BaseAgent
from schemas.task_schema import TaskRequest, TaskResult

logger = logging.getLogger(__name__)


class AgentManager:
    """Manages all agents in the framework."""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}

    async def register_agent(self, agent: BaseAgent):
        """Add an agent to the manager."""
        self.agents[agent.id] = agent
        logger.info(f"Registered agent: {agent.name} ({agent.id})")

    async def send_task(self, agent_id: str, task: TaskRequest) -> TaskResult:
        """Send a task to a specific agent by ID, with auto-routing support."""
        if agent_id == "auto":
            agent = self._select_agent_for_task(task)
            if not agent:
                logger.error(f"No suitable agent found for task type '{task.task_type}'")
                return TaskResult(agent_id="auto", success=False, data={}, error="No suitable agent")
        else:
            agent = self.agents.get(agent_id)
            if not agent:
                logger.error(f"Agent '{agent_id}' not found")
                return TaskResult(agent_id=agent_id, success=False, data={}, error="Agent not found")

        return await agent.process_input(task)

    async def route_task(self, task: TaskRequest) -> TaskResult:
        """Route a task automatically to the appropriate agent."""
        return await self.send_task(task.receiver, task)

    async def dispatch_plan(self, planner_id: str, plan: List[TaskRequest]) -> List[TaskResult]:
        """Execute a list of subtasks concurrently, with auto-routing."""
        tasks = [self.send_task(subtask.receiver, subtask) for subtask in plan]
        results: List[TaskResult] = await asyncio.gather(*tasks, return_exceptions=False)
        return results

    def get_agent_stats(self) -> Dict[str, any]:
        """Return basic statistics about registered agents."""
        stats = {
            "total_agents": len(self.agents),
            "agents": {
                agent_id: {
                    "name": agent.name,
                    "capabilities": [tool.name for tool in agent.tools]
                }
                for agent_id, agent in self.agents.items()
            }
        }
        return stats

    def _select_agent_for_task(self, task: TaskRequest) -> BaseAgent:
        """
        Determine the best agent for a task automatically.
        Priority:
          1. Agent with matching tool for the task_type
          2. Agent whose name matches task_type keyword
          3. Fallback to first registered agent
        """
        # 1️⃣ Tool match
        for agent in self.agents.values():
            for tool in agent.tools:
                if tool.name.lower() in task.task_type.lower():
                    logger.info(f"Auto-routing task '{task.task_type}' to {agent.name} via tool match")
                    return agent

        # 2️⃣ Name match / simple keyword heuristic
        for agent in self.agents.values():
            if task.task_type.lower() in agent.name.lower():
                logger.info(f"Auto-routing task '{task.task_type}' to {agent.name} via name match")
                return agent

        # 3️⃣ Fallback: first registered agent
        agent = next(iter(self.agents.values()), None)
        if agent:
            logger.info(f"No exact match found. Routing task '{task.task_type}' to first agent: {agent.name}")
        return agent
