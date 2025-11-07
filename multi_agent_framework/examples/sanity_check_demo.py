"""
Multi-Agent Framework Demo
==========================

Demonstrates the async multi-agent framework with:
1. Agent registration
2. Simple task execution
3. Complex planning and execution
4. Concurrent operations
5. Error handling

Run: python examples/sanity_check_demo.py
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


async def demo_basic_tasks():
    """Demo 1: Basic task execution with single agents"""
    print("\n" + "=" * 70)
    print("DEMO 1: Basic Task Execution")
    print("=" * 70 + "\n")

    # Initialize components
    model = OllamaModel(model_name="llama3.1:8b")
    calc_tool = CalculatorTool()

    # Create a research agent
    researcher = ResearchAgent(
        agent_id="researcher_1",
        name="AI Researcher",
        model=model,
        max_depth=2
    )

    # Create a planning agent
    planner = PlanningAgent(
        agent_id="planner_1",
        name="Task Planner",
        model=model,
        tools=[calc_tool]
    )

    # Test research task
    print("📊 Task 1: Research Request")
    research_task = TaskRequest(
        sender="user",
        receiver=researcher.id,
        task_type="research",
        payload={"query": "What are the benefits of async programming in Python?"}
    )

    result = await researcher.process_input(research_task)
    print(f"✓ Success: {result.success}")
    print(f"✓ Summary: {result.data.get('summary', 'N/A')[:200]}...")
    print(f"✓ Execution time: {result.execution_time:.2f}s\n")

    # Test planning task
    print("📋 Task 2: Planning Request")
    planning_task = TaskRequest(
        sender="user",
        receiver=planner.id,
        task_type="plan",
        payload={"goal": "Build a simple web scraper in Python"}
    )

    result = await planner.process_input(planning_task)
    print(f"✓ Success: {result.success}")
    print(f"✓ Tasks generated: {result.data.get('task_count', 0)}")
    print(f"✓ Execution time: {result.execution_time:.2f}s\n")


async def demo_agent_manager():
    """Demo 2: Using AgentManager for coordination"""
    print("\n" + "=" * 70)
    print("DEMO 2: Agent Manager Coordination")
    print("=" * 70 + "\n")

    # Setup
    model = OllamaModel(model_name="llama3.1:8b")
    calc_tool = CalculatorTool()

    # Create agents
    researcher = ResearchAgent(
        agent_id="researcher_1",
        name="AI Researcher",
        model=model
    )

    planner = PlanningAgent(
        agent_id="planner_1",
        name="Task Planner",
        model=model,
        tools=[calc_tool]
    )

    # Create manager and register agents
    manager = AgentManager()
    await manager.register_agent(researcher)
    await manager.register_agent(planner)

    print("✓ Agents registered\n")

    # Show agent stats
    stats = manager.get_agent_stats()
    print(f"📊 Agent Statistics:")
    print(f"  Total agents: {stats['total_agents']}")
    for agent_id, info in stats['agents'].items():
        print(f"  - {info['name']} ({agent_id}): {info['capabilities']}")
    print()

    # Test automatic routing
    print("🔀 Task 3: Automatic Routing")
    task = TaskRequest(
        sender="user",
        receiver="auto",
        task_type="research",
        payload={"query": "What is machine learning?"}
    )

    result = await manager.route_task(task)
    print(f"✓ Routed to: {result.agent_id}")
    print(f"✓ Success: {result.success}\n")


async def demo_concurrent_execution():
    """Demo 3: Plan execution with concurrent subtasks"""
    print("\n" + "=" * 70)
    print("DEMO 3: Concurrent Plan Execution")
    print("=" * 70 + "\n")

    # Setup
    model = OllamaModel(model_name="llama3.1:8b")

    researcher = ResearchAgent(
        agent_id="researcher_1",
        name="AI Researcher",
        model=model
    )

    planner = PlanningAgent(
        agent_id="planner_1",
        name="Task Planner",
        model=model
    )

    manager = AgentManager()
    await manager.register_agent(researcher)
    await manager.register_agent(planner)

    # Create a plan
    print("📋 Creating execution plan...")
    planning_task = TaskRequest(
        sender="user",
        receiver=planner.id,
        task_type="plan",
        payload={"goal": "Research the top 3 programming languages in 2024"}
    )

    plan_result = await manager.send_task(planner.id, planning_task)

    if plan_result.success:
        plan = plan_result.data['plan']
        print(f"✓ Plan created with {len(plan)} subtasks\n")

        # Execute plan concurrently
        print("⚡ Executing plan concurrently...")
        results = await manager.dispatch_plan(planner.id, plan)

        # Show results
        success_count = sum(1 for r in results if r.success)
        print(f"\n✓ Execution complete: {success_count}/{len(results)} succeeded")

        for i, result in enumerate(results, 1):
            status = "✓" if result.success else "✗"
            print(f"  {status} Subtask {i}: {result.agent_id}")


async def demo_error_handling():
    """Demo 4: Error handling and recovery"""
    print("\n" + "=" * 70)
    print("DEMO 4: Error Handling")
    print("=" * 70 + "\n")

    model = OllamaModel(model_name="llama3.1:8b")
    researcher = ResearchAgent(
        agent_id="researcher_1",
        name="AI Researcher",
        model=model
    )

    # Test 1: Wrong task type
    print("❌ Test 1: Sending wrong task type")
    wrong_task = TaskRequest(
        sender="user",
        receiver=researcher.id,
        task_type="plan",  # ResearchAgent expects 'research'
        payload={"goal": "Test"}
    )

    result = await researcher.process_input(wrong_task)
    print(f"✓ Error caught: {result.error}\n")

    # Test 2: Missing required parameter
    print("❌ Test 2: Missing required parameter")
    missing_param_task = TaskRequest(
        sender="user",
        receiver=researcher.id,
        task_type="research",
        payload={}  # Missing 'query'
    )

    result = await researcher.process_input(missing_param_task)
    print(f"✓ Error caught: {result.error}\n")


async def main():
    """Run all demos"""
    setup_logging(level=logging.INFO)

    print("\n" + "🤖 Multi-Agent Framework Demo 🤖".center(70))
    print("=" * 70)

    try:
        # Run demos
        await demo_basic_tasks()
        await demo_agent_manager()
        await demo_concurrent_execution()
        await demo_error_handling()

        print("\n" + "=" * 70)
        print("✅ All demos completed successfully!")
        print("=" * 70 + "\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}", exc_info=True)
        print(f"\n❌ Demo failed: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())