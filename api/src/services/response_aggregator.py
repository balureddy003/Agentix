from typing import List, Dict

def aggregate_workflow_results(steps_executed: List[Dict]) -> Dict:
    """
    Aggregates all step results into a structured API response payload.

    Args:
        steps_executed (List[Dict]): List of executed steps with their results.

    Returns:
        Dict: Aggregated API response payload.
    """
    response_payload = {
        "summary": None,
        "external_data": None,
        "final_response": None,
        "step_results": []
    }

    for step in steps_executed:
        step_type = step.get("type")
        action = step.get("action")
        result = step.get("result")

        # Collect specific results
        if action == "summarize_text":
            response_payload["summary"] = result
        elif action == "external_api_call":
            response_payload["external_data"] = result
        elif action == "final_response":
            response_payload["final_response"] = result

        # Append raw step results
        response_payload["step_results"].append({
            "step": step.get("step"),
            "type": step_type,
            "action": action,
            "result": result
        })

    return response_payload