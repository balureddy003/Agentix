from .registry import AGENT_REGISTRY, TOOL_REGISTRY
from typing import Dict, Any, List
from dataclasses import dataclass, field
import traceback
import logging
import re

logger = logging.getLogger("workflow_orchestrator")

@dataclass
class WorkflowState:
    session_id: str
    variables: Dict[str, Any] = field(default_factory=dict)
    steps_executed: List[Dict[str, Any]] = field(default_factory=list)

# Recursive Placeholder Resolver supporting nested keys
def resolve_placeholders(input_data, variables):
    def _resolve_string(s):
        matches = re.findall(r"{{(.*?)}}", s)
        for match in matches:
            keys = match.split('.')
            value = variables
            for key in keys:
                value = value.get(key, f"{{{{{match}}}}}")
                if not isinstance(value, dict):
                    break
            s = s.replace(f"{{{{{match}}}}}", str(value))
        return s

    if isinstance(input_data, str):
        return _resolve_string(input_data)
    elif isinstance(input_data, dict):
        return {k: resolve_placeholders(v, variables) for k, v in input_data.items()}
    elif isinstance(input_data, list):
        return [resolve_placeholders(item, variables) for item in input_data]
    return input_data

async def execute_step(state: WorkflowState, step_config: dict) -> WorkflowState:
    step_name = step_config.get("name", "Unnamed Step")
    step_type = step_config.get("type")
    action = step_config.get("action")
    condition = step_config.get("condition")
    retry_count = step_config.get("retry_count", 0)
    retry_backoff = step_config.get("retry_backoff", 0)
    input_data = step_config.get("input")

    # Enhanced Placeholder Resolution
    input_data = resolve_placeholders(input_data, state.variables)

    # Conditional Execution
    if condition:
        condition_str = resolve_placeholders(condition, state.variables)
        try:
            if not eval(condition_str):
                print(f"[Orchestrator] Skipping step '{step_name}' due to condition: {condition_str}")
                return state
        except Exception as e:
            print(f"[ERROR] Invalid condition expression '{condition_str}' for step '{step_name}': {str(e)}")
            return state

    print(f"[Orchestrator] Executing step: {step_name} | Type: {step_type} | Action: {action} | Input: {input_data}")

    attempt = 0
    while attempt <= retry_count:
        try:
            result = None
            if step_type == "agent":
                if action not in AGENT_REGISTRY:
                    raise ValueError(f"Action '{action}' not found in AGENT_REGISTRY")
                result = await AGENT_REGISTRY[action](input_data, state.variables)
            elif step_type == "tool":
                if action not in TOOL_REGISTRY:
                    raise ValueError(f"Action '{action}' not found in TOOL_REGISTRY")
                result = await TOOL_REGISTRY[action](input_data, state.variables)
            else:
                raise ValueError(f"Unsupported step type: {step_type}")

            print(f"[Orchestrator] Step '{step_name}' executed successfully with result: {result}")

            if isinstance(result, dict) and "set_variables" in result:
                state.variables.update(result["set_variables"])
            elif isinstance(result, dict):
                state.variables.update(result)

            state.steps_executed.append({
                "step": step_name,
                "type": step_type,
                "action": action,
                "result": result
            })
            break  # Success, exit retry loop

        except Exception as e:
            error_message = str(e) if str(e) else "Unknown Error occurred"
            print(f"[ERROR] Failed during step execution | Step: {step_config} | Error: {error_message}")
            print(traceback.format_exc())
            attempt += 1
            if attempt > retry_count:
                state.steps_executed.append({
                    "step": step_name,
                    "type": step_type,
                    "action": action,
                    "result": f"Error: {error_message}"
                })
            else:
                print(f"[Orchestrator] Retrying step '{step_name}' (Attempt {attempt}/{retry_count}) after {retry_backoff}s backoff.")
                import asyncio
                await asyncio.sleep(retry_backoff)

    return state