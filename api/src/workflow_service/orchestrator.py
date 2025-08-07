# File: orchestrator.py

from .workflow_state import WorkflowState
from .registry import AGENT_REGISTRY, TOOL_REGISTRY
from utils.context_utils import resolve_placeholders
from typing import Dict, Any, List
from dataclasses import dataclass, field
import traceback
import logging
import re
from utils.context_provider import inject_context_variables
from utils.expression_evaluator import safe_eval
from models.schemas import WorkflowExecutionLog
from rag.context_graph import ContextGraphManager

logger = logging.getLogger("workflow_orchestrator")

# [1] LangGraph DAG Execution using run_langgraph_dag
from dag.langgraph_dag import run_langgraph_dag

async def execute_workflow_with_langgraph(workflow_definition: dict, state: WorkflowState):
    input_text = state.variables.get("input_text", "Default input")
    try:
        dag_result = await run_langgraph_dag(input_text)
        state.variables["dag_result"] = dag_result
        state.variables["summary_result"] = dag_result.get("summary", "No summary")
        state.steps_executed.append({
            "step": "langgraph_dag",
            "type": "dag",
            "action": "run_langgraph_dag",
            "result": dag_result
        })
    except Exception as e:
        print(f"[ERROR] LangGraph DAG execution failed: {e}")
        state.variables["dag_result"] = f"Error: {str(e)}"
        state.variables["summary_result"] = f"Error: {str(e)}"
    return state

def get_next_step(steps: list, current_step_name: str) -> dict:
    found_current = False
    for step in steps:
        if found_current:
            return step
        if step.get("name") == current_step_name:
            found_current = True
    return None

async def execute_step(state: WorkflowState, step_config: dict) -> WorkflowState:
    step_name = step_config.get("name", "Unnamed Step")
    print(f"[Orchestrator] Processing step config: {step_config}")

    if not state.variables.get("_context_injected", False):
        state.variables = await inject_context_variables(state.variables)
        state.variables.setdefault("tenant", None)
        state.variables["_context_injected"] = True

    step_type = step_config.get("type")
    action = step_config.get("action")
    condition = step_config.get("condition")
    retry_count = step_config.get("retry_count", 0)
    retry_backoff = step_config.get("retry_backoff", 0)
    input_data = step_config.get("input")

    variables_with_context = dict(state.variables)
    variables_with_context["last_step_result"] = state.variables.get("last_step_result", {})
    variables_with_context["steps_executed"] = state.steps_executed

    if condition:
        condition_str = resolve_placeholders(condition, variables_with_context)
        try:
            if not safe_eval(condition_str, variables_with_context):
                print(f"[Orchestrator] Skipping step '{step_name}' due to condition: {condition_str}")
                return state
        except Exception as e:
            print(f"[ERROR] Invalid condition expression '{condition_str}' for step '{step_name}': {str(e)}")
            return state

    input_data = resolve_placeholders(input_data, variables_with_context)

    if step_config.get("use_context_graph", False):
        context_graph = ContextGraphManager(tenant=state.variables.get("tenant"))
        input_data = await context_graph.enrich_input_with_context(input_data)

    if state.variables.get("_context_graph_enabled"):
        state.variables.setdefault("context_graph_trace", []).append({
            "step": step_name,
            "input": input_data,
            "action": action
        })

    print(f"[Orchestrator] Executing step: {step_name} | Type: {step_type} | Action: {action} | Input: {input_data}")

    attempt = 0
    while attempt <= retry_count:
        try:
            result = None
            tenant = state.variables.get("tenant")
            if step_type == "agent":
                assert action in AGENT_REGISTRY, f"Agent action '{action}' not found."
                result = await AGENT_REGISTRY[action](input_data, state.variables, tenant=tenant)
            elif step_type == "tool":
                assert action in TOOL_REGISTRY, f"Tool action '{action}' not found."
                result = await TOOL_REGISTRY[action](input_data, state.variables, tenant=tenant)
            else:
                raise ValueError(f"Unsupported step type: {step_type}")

            if state.variables.get("_context_graph_enabled"):
                state.variables["context_graph_trace"][-1]["output"] = result

            print(f"[Orchestrator] Step '{step_name}' executed successfully with result: {result}")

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
            break

        except Exception as e:
            error_message = str(e) or "Unknown error"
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
                import asyncio
                await asyncio.sleep(retry_backoff)

    if "condition" in step_config:
        condition_str = resolve_placeholders(step_config["condition"], variables_with_context)
        try:
            condition_result = safe_eval(condition_str, variables_with_context)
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
                aggregated_actions[action_key] = existing + [result] if isinstance(existing, list) else [existing, result]

    summary["response"].update(aggregated_actions)
    summary["response"]["step_results"] = state.steps_executed

    if "_context_graph_enabled" in state.variables:
        summary["response"]["context_graph_trace"] = state.variables.get("context_graph_trace", [])

    return summary

async def execute_workflow(state: WorkflowState, workflow_definition: dict) -> WorkflowState:
    steps = workflow_definition.get("steps", [])
    step_pointer = steps[0] if steps else None

    if workflow_definition.get("context_graph_enabled", False):
        state.variables["_context_graph_enabled"] = True

    while step_pointer:
        state = await execute_step(state, step_pointer)
        state.variables.setdefault("last_step_result", {}).setdefault("status", "success")

        next_step_name = state.variables.pop("next_step", None)
        step_pointer = next((s for s in steps if s["name"] == next_step_name), None) if next_step_name else get_next_step(steps, step_pointer.get("name"))

    try:
        await WorkflowExecutionLog(
            session_id=state.session_id,
            tenant=state.variables.get("tenant"),
            variables=state.variables,
            steps_executed=state.steps_executed
        ).insert()
    except Exception as e:
        print(f"[ERROR] Failed to save workflow execution log: {e}")

    return state