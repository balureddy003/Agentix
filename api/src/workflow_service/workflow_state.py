from pydantic import BaseModel, Field
from typing import Dict, List, Any

class WorkflowState(BaseModel):
    session_id: str
    variables: Dict[str, Any] = Field(default_factory=dict)
    steps_executed: List[Dict[str, Any]] = Field(default_factory=list)
    agent_context: Dict[str, Dict[str, Any]] = Field(default_factory=dict)  # New