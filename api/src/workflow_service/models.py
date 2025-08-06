from beanie import Document
from datetime import datetime
from typing import List, Dict, Any

class ExecutionTrace(Document):
    session_id: str
    workflow_name: str
    steps_executed: List[Dict[str, Any]]
    status: str  # e.g., "success", "failed", "in_progress"
    timestamp: datetime