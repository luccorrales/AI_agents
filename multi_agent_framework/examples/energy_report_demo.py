"""
Energy Report Demo
==================

Simulates multi-agent collaboration to produce a research report
with calculations, combining AI research and tool usage.

Run: python examples/energy_report_demo.py
"""
import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.ollama_model import OllamaModel
from tools.calculator_tool import CalculatorTool
from agents.research_agent import ResearchAgent
from agents.planning_agent import PlanningAgent
from managers.agent_manager import AgentManager
from schemas.task_schema import TaskRequest
from utils.logging_utils import setup_logging

logger = logging.getLogger(__name__)


async def generate_energy_report():
    print("\n" + "=" * 70)
    print("DEMO: Energy Trend Report Generation".center(70))
    print("=" * 70 + "\n")

    # Initialize model and tool
    model = OllamaModel(model_name="llama3.1:8b")
    calc_tool = CalculatorTool()  # ✅ removed name argument

    # Create agents
    researcher = ResearchAgent(
        agent_id="researcher_1",
        name="Energy Researcher",
        model=model,
        max_depth=2
    )

    planner = PlanningAgent(
        agent_id="planner_1",
        name="Energy Planner",
        model=model,
        tools=[calc_tool]
    )

    # Create agent manager
    manager = AgentManager()
    await manager.register_agent(researcher)
    await manager.register_agent(planner)

    # Step 1: Research energy trends
    research_task = TaskRequest(
        sender="user",
        receiver="researcher_1",
        task_type="research",
        payload={
            "query": (
                "Simulate a report on energy consumption trends in 2024, "
                "including electricity, gas, and renewable sources."
            )
        }
    )

    research_result = await manager.send_task("researcher_1", research_task)
    research_summary = research_result.data.get("summary", "")

    # Step 2: Planning calculation tasks based on research
    plan_goal = f"Analyze and calculate energy efficiency metrics based on the research:\n{research_summary}"
    planning_task = TaskRequest(
        sender="user",
        receiver="planner_1",
        task_type="plan",
        payload={"goal": plan_goal}
    )

    plan_result = await manager.send_task("planner_1", planning_task)
    plan_subtasks = plan_result.data.get("plan", [])

    # Convert plan into TaskRequests for demonstration
    subtask_requests = []
    for i, step in enumerate(plan_subtasks, 1):
        subtask_requests.append(
            TaskRequest(
                sender="planner_1",
                receiver="researcher_1",  # let Researcher execute subtasks
                task_type="research",
                payload={"query": f"Simulate calculation or explanation for: {step}"}
            )
        )

    # Step 3: Execute subtasks concurrently
    print("⚡ Executing subtasks concurrently...")
    subtask_results = await manager.dispatch_plan("planner_1", subtask_requests)

    # Step 4: Compile final report
    print("\n📄 Final Energy Report\n" + "-" * 50)
    print("🔹 Research Summary:\n", research_summary, "\n")
    print("🔹 Calculations / Explanations:")
    for i, r in enumerate(subtask_results, 1):
        print(f"  Step {i}: {r.data.get('summary', '[No data]')}")

    print("\n✅ Demo complete!")


async def main():
    setup_logging(level=logging.INFO)
    try:
        await generate_energy_report()
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
