from typing import Dict, Any, List
from dataclasses import dataclass, field

@dataclass
class WorkflowState:
    session_id: str
    variables: Dict[str, Any] = field(default_factory=dict)
    steps_executed: List[Dict[str, Any]] = field(default_factory=list)

    def update_variables(self, new_vars: Dict[str, Any]):
        self.variables.update(new_vars)

    def add_step_result(self, step_name: str, step_type: str, action: str, result: Any):
        self.steps_executed.append({
            "step": step_name,
            "type": step_type,
            "action": action,
            "result": result
        })

    def get_variable(self, key_path: str):
        keys = key_path.split(".")
        value = self.variables
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        return value