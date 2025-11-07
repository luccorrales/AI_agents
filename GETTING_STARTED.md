# Getting Started with Multi-Agent Framework

## Quick Setup Guide

### Step 1: Create Project Structure

Run the setup script to create the directory structure:

```bash
python setup_structure.py
```

This creates:
```
multi_agent_framework/
├── agents/
├── tools/
├── models/
├── managers/
├── schemas/
├── utils/
├── tests/
└── examples/
```

### Step 2: Copy Files

Copy all the provided Python files into their respective directories:

| File | Destination |
|------|------------|
| `base_agent.py` | `agents/` |
| `research_agent.py` | `agents/` |
| `planning_agent.py` | `agents/` |
| `tool_interface.py` | `tools/` |
| `calculator_tool.py` | `tools/` |
| `model_interface.py` | `models/` |
| `ollama_model.py` | `models/` |
| `mock_model.py` | `models/` |
| `agent_manager.py` | `managers/` |
| `task_schema.py` | `schemas/` |
| `logging_utils.py` | `utils/` |
| `demo.py` | `examples/` |
| `simple_demo.py` | `examples/` |
| `requirements.txt` | root |
| `README.md` | root |

### Step 3: Install Dependencies

```bash
cd multi_agent_framework
pip install -r requirements.txt
```

### Step 4: Test Without Ollama (Optional)

Run the simple demo that uses MockModel (no external dependencies):

```bash
python examples/simple_demo.py
```

Expected output:
```
🤖 Simple Multi-Agent Framework Demo 🤖
(Using MockModel - No external dependencies required)

======================================================================
 DEMO: Research Agent with Mock Model
======================================================================

📊 Executing research task...
Query: What are the benefits of async programming?

Status: ✅ SUCCESS
...
```

### Step 5: Setup Ollama (For Real LLM)

1. Install Ollama from [https://ollama.ai](https://ollama.ai)

2. Pull a model:
```bash
ollama pull llama3.1:8b
```

3. Verify it's running:
```bash
ollama list
```

### Step 6: Run Full Demo

```bash
python examples/sanity_check_demo.py
```

## Understanding the Architecture

### 1. Agents (`agents/`)

**BaseAgent** - Abstract foundation
- Defines `process_input()` interface
- Handles tool selection
- Manages state

**ResearchAgent** - Information gathering
```python
researcher = ResearchAgent(
    agent_id="r1",
    name="Researcher",
    model=model,
    max_depth=3
)

task = TaskRequest(
    sender="user",
    receiver="r1",
    task_type="research",
    payload={"query": "Python async programming"}
)

result = await researcher.process_input(task)
```

**PlanningAgent** - Task decomposition
```python
planner = PlanningAgent(
    agent_id="p1",
    name="Planner",
    model=model,
    max_subtasks=10
)

task = TaskRequest(
    sender="user",
    receiver="p1",
    task_type="plan",
    payload={"goal": "Build a web scraper"}
)

result = await planner.process_input(task)
# result.data['plan'] contains list of subtasks
```

### 2. Models (`models/`)

**ModelInterface** - Abstract LLM interface
- Retry logic
- Timeout handling
- Error recovery

**OllamaModel** - Local LLM integration
```python
model = OllamaModel(
    model_name="llama3.1:8b",
    temperature=0.7,
    system_prompt="You are a helpful assistant"
)

response = await model.generate("What is Python?")
```

**MockModel** - Testing without LLM
```python
model = MockModel(latency=0.3)
model.add_response("python", "Python is a programming language...")
```

### 3. Tools (`tools/`)

**ToolInterface** - Abstract tool interface
```python
class MyTool(ToolInterface):
    def __init__(self):
        super().__init__(
            name="mytool",
            description="Does something useful"
        )
    
    async def execute(self, input_data: str) -> str:
        # Your tool logic here
        return "result"
```

**CalculatorTool** - Mathematical operations
```python
calc = CalculatorTool()
result = await calc.execute("2 + 2")  # "4"
```

### 4. Manager (`managers/`)

**AgentManager** - Multi-agent coordination
```python
manager = AgentManager()

# Register agents
await manager.register_agent(researcher)
await manager.register_agent(planner)

# Send task to specific agent
result = await manager.send_task("r1", task)

# Auto-route based on task type
result = await manager.route_task(task)

# Execute plan concurrently
results = await manager.dispatch_plan("p1", plan)
```

### 5. Schemas (`schemas/`)

**TaskRequest** - Input validation
```python
task = TaskRequest(
    sender="user",
    receiver="agent_1",
    task_type="research",
    payload={"query": "something"},
    priority=7  # 1-10
)
```

**TaskResult** - Output validation
```python
result = TaskResult(
    agent_id="agent_1",
    success=True,
    data={"key": "value"},
    execution_time=1.5
)
```

## Common Patterns

### Pattern 1: Single Agent Task

```python
import asyncio
from models.ollama_model import OllamaModel
from agents.research_agent import ResearchAgent
from schemas.task_schema import TaskRequest

async def main():
    model = OllamaModel()
    agent = ResearchAgent("r1", "Researcher", model)
    
    task = TaskRequest(
        sender="user",
        receiver="r1",
        task_type="research",
        payload={"query": "AI trends"}
    )
    
    result = await agent.process_input(task)
    print(result.data['summary'])

asyncio.run(main())
```

### Pattern 2: Plan and Execute

```python
async def plan_and_execute():
    model = OllamaModel()
    manager = AgentManager()
    
    # Create agents
    planner = PlanningAgent("p1", "Planner", model)
    researcher = ResearchAgent("r1", "Researcher", model)
    
    await manager.register_agent(planner)
    await manager.register_agent(researcher)
    
    # Create plan
    plan_task = TaskRequest(
        sender="user",
        receiver="p1",
        task_type="plan",
        payload={"goal": "Research top 3 programming languages"}
    )
    
    plan_result = await manager.send_task("p1", plan_task)
    
    # Execute plan
    if plan_result.success:
        results = await manager.dispatch_plan(
            "p1",
            plan_result.data['plan']
        )
        
        for r in results:
            if r.success:
                print(r.data)
```

### Pattern 3: Custom Agent

```python
from multi_agent_framework.agents.base_agent import BaseAgent
from schemas.task_schema import TaskRequest, TaskResult


class DataAnalysisAgent(BaseAgent):
    async def process_input(self, task: TaskRequest) -> TaskResult:
        if task.task_type != 'analyze':
            return TaskResult(
                agent_id=self.id,
                success=False,
                data={},
                error="Wrong task type"
            )

        data = task.payload.get('data')

        # Use model for analysis
        prompt = f"Analyze this data and provide insights: {data}"
        analysis = await self.respond_with_model(prompt)

        # Use tool if available
        calc_tool = self.get_tool_by_name('calculator')
        if calc_tool:
            stats = await calc_tool.execute("...")

        return TaskResult(
            agent_id=self.id,
            success=True,
            data={'analysis': analysis}
        )
```

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution**: Make sure you're running from the correct directory:
```bash
cd multi_agent_framework
python examples/sanity_check_demo.py
```

### Issue: Ollama connection failed

**Solution**: Ensure Ollama is running:
```bash
# Check if Ollama is running
ollama list

# If not, start it (usually auto-starts after install)
# Or run: ollama serve
```

### Issue: Model timeout

**Solution**: Increase timeout in model:
```python
model = OllamaModel()
model.timeout = 60.0  # Increase to 60 seconds
```

### Issue: Import errors with pydantic

**Solution**: Ensure correct pydantic version:
```bash
pip install "pydantic>=2.0.0"
```

## Next Steps

1. ✅ Run `simple_demo.py` to verify setup
2. ✅ Install Ollama and run `demo.py`
3. ✅ Read through agent implementations
4. ✅ Create your own custom agent
5. ✅ Add new tools (web search, file operations, etc.)
6. ✅ Integrate with different LLM providers
7. ✅ Build your own multi-agent application!

## Resources

- **Framework Documentation**: See README.md
- **Ollama Documentation**: https://ollama.ai/docs
- **Pydantic Documentation**: https://docs.pydantic.dev
- **asyncio Guide**: https://docs.python.org/3/library/asyncio.html

## Need Help?

- Review the examples in `examples/`
- Check the docstrings in each module
- Look at the test files in `tests/`
- Open an issue on GitHub

Happy building! 🚀