# NOTE: Ensure this module is imported in orchestrator.py to trigger agent/tool registrations.
from typing import Dict, Callable, Any

import sys
import inspect
import importlib

from .llm_client import invoke_llm
from utils.context_provider import resolve_placeholders
AGENT_REGISTRY: Dict[str, Callable[[str, dict], Any]] = {}
TOOL_REGISTRY: Dict[str, Callable[[str, dict], Any]] = {}

def register_agent(action_name: str):
    def decorator(func: Callable[[str, dict], Any]):
        func._agent_action_name = action_name
        AGENT_REGISTRY[action_name] = func
        return func
    return decorator

def register_tool(action_name: str):
    def decorator(func: Callable[[str, dict], Any]):
        func._tool_action_name = action_name
        TOOL_REGISTRY[action_name] = func
        return func
    return decorator

@register_agent('summarize_text')
async def summarize_text(input_data: str, variables: dict = None, tenant: str = "default") -> dict:
    variables = variables or {}
    tenant = variables.get("tenant", tenant)
    task_type = variables.get("task_type", "summarization")
    print(f"[Agent] Summarizing text: {input_data} | Tenant: {tenant}")
    response = await invoke_llm(input_text=input_data, task_type=task_type, tenant=tenant)
    print(f"[Agent] LLM Response: {response}")
    return {"summary_result": response.get("response", "No content found")}

@register_agent('final_response')
async def final_response(input_data: str, variables: dict = None, tenant: str = "default") -> dict:
    variables = variables or {}
    tenant = variables.get("tenant", tenant)
    task_type = variables.get("task_type", "finalization")
    resolved_input = resolve_placeholders(input_data, variables)
    response = await invoke_llm(input_text=resolved_input, task_type=task_type, tenant=tenant)
    return {"final_response": response.get("response", "No response content")}

@register_tool('external_api_call')
async def external_api_call(input_data: str, variables: dict = None, tenant: str = "default") -> dict:
    variables = variables or {}
    tenant = variables.get("tenant", tenant)
    task_type = variables.get("task_type", "external_api_call")
    resolved_input = resolve_placeholders(input_data, variables)
    return {"set_variables": {"external_data": f"Fetched external data for: {resolved_input}" }}


# --- Dynamic module discovery logic ---
def auto_register_actions():
    current_module = sys.modules[__name__]
    for name, obj in inspect.getmembers(current_module):
        if callable(obj) and hasattr(obj, "_agent_action_name"):
            AGENT_REGISTRY[obj._agent_action_name] = obj
        if callable(obj) and hasattr(obj, "_tool_action_name"):
            TOOL_REGISTRY[obj._tool_action_name] = obj

# Auto-register actions at module load
auto_register_actions()
print(f"[Registry] Loaded Agent Actions: {list(AGENT_REGISTRY.keys())}")
print(f"[Registry] Loaded Tool Actions: {list(TOOL_REGISTRY.keys())}")