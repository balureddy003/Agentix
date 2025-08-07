from datetime import datetime
from beanie import Document
from typing import List, Optional
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from beanie import Document
from pydantic import BaseModel, Field

class Provider(Document):
    name: str
    type: str
    api_base: str
    api_key: Optional[str]
    models: List[str]

class RoutingPolicy(Document):
    task_type: str
    preferred_provider: str
    fallback_providers: List[str]

class Tenant(Document):
    name: str
    environments: List[str]
    api_keys: List[str]
    roles: List[str]

class LLMInvokeRequest(BaseModel):
    task_type: str
    tenant: str
    input_text: str
class AgentSession(Document):
    tenant: str
    session_id: str
    task_type: str
    input_text: str
    response_text: str
    timestamp: datetime
class ExecutionTrace(Document):
    session_id: str
    workflow_name: str
    steps_executed: List[dict]
    status: str  # e.g., "success", "failed", "in_progress"
    timestamp: datetime

class ContextData(Document):
    tenant: str
    variables: dict[str, str]
    updated_at: datetime

from beanie import Document
from typing import List, Optional, Dict
from pydantic import Field

class WorkflowStepConfig(Document):
    name: str
    type: str  # agent/tool/system
    action: str
    input: str
    condition: Optional[str] = None
    on_true: Optional[str] = None
    on_false: Optional[str] = None
    retry_count: Optional[int] = 0
    retry_backoff: Optional[int] = 0

class WorkflowDefinition(Document):
    name: str = Field(unique=True)
    description: Optional[str]
    steps: List[WorkflowStepConfig]
    created_by: str
    updated_by: Optional[str]
    metadata: Optional[Dict[str, str]] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "WorkflowDefinitions"  # MongoDB Collection Name
        
class AgentContext(Document):
    session_id: str
    tenant: str
    context_variables: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "agent_contexts"


class StepResult(BaseModel):
    step_name: str
    result: Dict[str, Any]
    status: str  # success | failure | skipped
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PersistentWorkflow(Document):
    session_id: str
    tenant: str
    workflow_name: str
    input_payload: Dict[str, Any]
    step_results: List[StepResult] = Field(default_factory=list)
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "persistent_workflows"

class WorkflowExecutionLog(Document):
    session_id: str
    workflow_name: str
    steps_executed: List[Dict[str, Any]]
    final_result: Dict[str, Any]
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "workflow_execution_logs"