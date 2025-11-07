#!/usr/bin/env python3
"""
Multi-Agent Framework - Complete Project Generator
Creates a clean, professional multi-file async agent framework
"""

import os
from pathlib import Path
import shutil


def create_structure():
    """Create the complete project structure with all files"""

    base = Path("multi_agent_framework")

    # Remove existing directory if it exists
    if base.exists():
        print(f"⚠️  Removing existing directory: {base}")
        shutil.rmtree(base)

    # Directory structure
    dirs = [
        "agents",
        "tools",
        "models",
        "managers",
        "schemas",
        "utils",
        "tests",
        "examples",
    ]

    print(f"📁 Creating project structure...")
    for d in dirs:
        (base / d).mkdir(parents=True, exist_ok=True)
        # Create __init__.py for each package
        (base / d / "__init__.py").touch()
        print(f"  ✓ {d}/")

    print(f"\n✅ Project structure created at: {base.absolute()}")
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("\n1. Copy the provided Python files into the structure:")
    print("   - agents/base_agent.py")
    print("   - agents/research_agent.py")
    print("   - agents/planning_agent.py")
    print("   - tools/tool_interface.py")
    print("   - tools/calculator_tool.py")
    print("   - models/model_interface.py")
    print("   - models/ollama_model.py")
    print("   - managers/agent_manager.py")
    print("   - schemas/task_schema.py")
    print("   - utils/logging_utils.py")
    print("   - examples/sanity_check_demo.py")
    print("   - requirements.txt")
    print("   - README.md")

    print("\n2. Install Ollama and pull model:")
    print("   ollama pull llama3.1:8b")

    print("\n3. Install dependencies:")
    print("   cd multi_agent_framework")
    print("   pip install -r requirements.txt")

    print("\n4. Run the demo:")
    print("   python examples/sanity_check_demo.py")

    print("\n" + "=" * 70)

    # Create a simple test file
    test_content = '''"""
Basic tests for the framework
"""
import pytest
from schemas.task_schema import TaskRequest, TaskResult

def test_task_request_creation():
    """Test TaskRequest schema validation"""
    task = TaskRequest(
        sender="test",
        receiver="agent_1",
        task_type="test",
        payload={"key": "value"}
    )
    assert task.sender == "test"
    assert task.task_type == "test"

def test_task_result_creation():
    """Test TaskResult schema validation"""
    result = TaskResult(
        agent_id="agent_1",
        success=True,
        data={"result": "test"}
    )
    assert result.success is True
    assert result.agent_id == "agent_1"
'''

    (base / "tests" / "test_basic.py").write_text(test_content)
    print(f"\n📝 Created sample test file: tests/test_basic.py")

    return base


if __name__ == "__main__":
    create_structure()