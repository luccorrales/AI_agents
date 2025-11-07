"""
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
