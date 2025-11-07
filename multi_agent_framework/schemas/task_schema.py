"""
Task Schemas
============

Defines structured data for tasks, results, and agent state.
All schemas use Pydantic for validation and type safety.
"""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional


class TaskRequest(BaseModel):
    """Schema for tasks sent to agents."""
    sender: str
    receiver: str
    task_type: str
    payload: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class TaskResult(BaseModel):
    """Schema for results returned by agents."""
    agent_id: str
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    execution_time: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentState(BaseModel):
    """Schema to store agent-specific state."""
    context: Dict[str, Any] = Field(default_factory=dict)
    memory: List[Dict[str, Any]] = Field(default_factory=list)
