from typing import Dict, Callable, Any

from .llm_client import invoke_llm


async def summarize_text(input_data: str, variables: dict = {}) -> str:
    print(f"[Agent] Summarizing text: {input_data}")
    tenant = variables.get("tenant", "default")
    response = await invoke_llm(input_text=input_data, task_type="summarization", tenant=tenant)
    print(f"[Agent] LLM Response: {response}")
    return response.get("content", "No content found")


async def external_api_call(input_data: str, state: dict) -> dict:
    return {"external_data": f"Fetched external data for: {input_data}"}


async def final_response(input_data: str, variables: dict = {}) -> str:
    tenant = variables.get("tenant", "default")
    print(f"[Agent] Finalizing response for tenant: {tenant}")
    response = await invoke_llm(input_text=input_data, task_type="finalization", tenant=tenant)
    print(f"[Agent] LLM Response: {response}")
    return response.get("content", "No content found")


AGENT_REGISTRY: Dict[str, Callable[[str, dict], Any]] = {
    "summarize_text": summarize_text,
    "final_response": final_response
}

TOOL_REGISTRY: Dict[str, Callable[[str, dict], Any]] = {
    "external_api_call": external_api_call
}