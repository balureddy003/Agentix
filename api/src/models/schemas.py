from datetime import datetime
from beanie import Document
from typing import List, Optional
from pydantic import BaseModel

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

class WorkflowDefinition(Document):
    name: str
    steps: List[dict]
    description: Optional[str] = None
    created_at: datetime