from .workflow_state import WorkflowState
from .registry import AGENT_REGISTRY, TOOL_REGISTRY
def get_next_step(steps, current_step_name):
    found = False
    for step in steps:
        if found:
            return step
        if step.get("name") == current_step_name:
            found = True
    return None
from utils.context_utils import resolve_placeholders
from typing import Dict, Any, List
from dataclasses import dataclass, field
import traceback
import logging
import re
from utils.context_provider import inject_context_variables

logger = logging.getLogger("workflow_orchestrator")



async def execute_step(state: WorkflowState, step_config: dict) -> WorkflowState:
    step_name = step_config.get("name", "Unnamed Step")
    print(f"[Orchestrator] Processing step config: {step_config}")
    # Inject context variables dynamically from context providers if not already injected
    if not state.variables.get("_context_injected", False):
        state.variables = await inject_context_variables(state.variables)
        # Ensure tenant is present in variables after injection
        if "tenant" not in state.variables:
            state.variables["tenant"] = None
        state.variables["_context_injected"] = True
    step_type = step_config.get("type")
    action = step_config.get("action")
    condition = step_config.get("condition")
    retry_count = step_config.get("retry_count", 0)
    retry_backoff = step_config.get("retry_backoff", 0)
    input_data = step_config.get("input")

    # Enhanced Placeholder Resolution including last_step_result and steps_executed
    variables_with_context = dict(state.variables)
    variables_with_context["last_step_result"] = state.variables.get("last_step_result", {})
    variables_with_context["steps_executed"] = state.steps_executed

    # Conditional Execution
    if condition:
        condition_str = resolve_placeholders(condition, variables_with_context)
        try:
            # Safe eval with variables_with_context as locals
            if not eval(condition_str, {"__builtins__": None}, variables_with_context):
                print(f"[Orchestrator] Skipping step '{step_name}' due to condition: {condition_str}")
                return state
        except Exception as e:
            print(f"[ERROR] Invalid condition expression '{condition_str}' for step '{step_name}': {str(e)}")
            return state

    input_data = resolve_placeholders(input_data, variables_with_context)

    print(f"[Orchestrator] Executing step: {step_name} | Type: {step_type} | Action: {action} | Input: {input_data}")

    attempt = 0
    while attempt <= retry_count:
        try:
            result = None
            if step_type == "agent":
                if action not in AGENT_REGISTRY:
                    raise ValueError(f"Action '{action}' not found in dynamic AGENT_REGISTRY")
                tenant = state.variables.get("tenant")
                if tenant is not None:
                    result = await AGENT_REGISTRY[action](input_data, state.variables, tenant=tenant)
                else:
                    result = await AGENT_REGISTRY[action](input_data, state.variables)
            elif step_type == "tool":
                if action not in TOOL_REGISTRY:
                    raise ValueError(f"Action '{action}' not found in dynamic TOOL_REGISTRY")
                tenant = state.variables.get("tenant")
                if tenant is not None:
                    result = await TOOL_REGISTRY[action](input_data, state.variables, tenant=tenant)
                else:
                    result = await TOOL_REGISTRY[action](input_data, state.variables)
            else:
                raise ValueError(f"Unsupported step type: {step_type}")

            print(f"[Orchestrator] Step '{step_name}' executed successfully with result: {result}")

            # Update dynamic variables for placeholder resolution
            if isinstance(result, dict):
                state.variables.update(result)
                if "summary_result" not in state.variables and "summary" in result:
                    state.variables["summary_result"] = result["summary"]
            elif isinstance(result, str):
                state.variables["summary_result"] = result

            state.steps_executed.append({
                "step": step_name,
                "type": step_type,
                "action": action,
                "result": result
            })

            state.variables["last_step_result"] = result if isinstance(result, dict) else {"value": result}

            # Ensure tenant value is retained after update
            if "tenant" in state.variables:
                tenant = state.variables["tenant"]
                state.variables["tenant"] = tenant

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

    # Handle conditional next_step based on condition
    if "condition" in step_config:
        condition_str = resolve_placeholders(step_config["condition"], variables_with_context)
        try:
            condition_result = eval(condition_str, {"__builtins__": None}, variables_with_context)
            next_step_key = "on_true" if condition_result else "on_false"
            next_step_name = step_config.get(next_step_key)
            if next_step_name:
                state.variables["next_step"] = next_step_name
        except Exception as e:
            print(f"[ERROR] Invalid condition expression '{condition_str}' for step '{step_name}': {str(e)}")

    return state

def aggregate_final_result(state: WorkflowState) -> Dict[str, Any]:
    summary = {
        "session_id": state.session_id,
        "status": "success",
        "response": {},
    }

    aggregated_actions = {}

    for step in state.steps_executed:
        result = step.get("result")
        action_key = step.get("action")
        if isinstance(result, str) and result.startswith("Error:"):
            summary["status"] = "failed"

        if action_key:
            if action_key not in aggregated_actions:
                aggregated_actions[action_key] = result
            else:
                existing = aggregated_actions[action_key]
                if isinstance(existing, list):
                    existing.append(result)
                else:
                    aggregated_actions[action_key] = [existing, result]

    summary["response"].update(aggregated_actions)
    summary["response"]["step_results"] = state.steps_executed
    return summary


# New function to execute the entire workflow
async def execute_workflow(state: WorkflowState, workflow_definition: dict) -> WorkflowState:
    steps = workflow_definition.get("steps", [])
    step_pointer = steps[0] if steps else None

    while step_pointer:
        state = await execute_step(state, step_pointer)
        # Ensure last_step_result includes a status attribute
        if "last_step_result" in state.variables and isinstance(state.variables["last_step_result"], dict):
            if "status" not in state.variables["last_step_result"]:
                state.variables["last_step_result"]["status"] = "success"

        # Check if conditional branching sets the next_step dynamically
        next_step_name = state.variables.get("next_step")
        if next_step_name:
            step_pointer = next((s for s in steps if s["name"] == next_step_name), None)
            state.variables.pop("next_step", None)
        else:
            step_pointer = get_next_step(steps, step_pointer.get("name"))

    return state