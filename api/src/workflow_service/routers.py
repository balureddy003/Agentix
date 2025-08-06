from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from .orchestrator import WorkflowState, execute_step
from services.response_aggregator import aggregate_workflow_results

import uuid
import yaml
import os
from models.schemas import ExecutionTrace as ExecutionTraceModel
router = APIRouter()

class WorkflowRequest(BaseModel):
    workflow_name: str
    context: dict = {}

@router.post("/execute")
async def execute_workflow(payload: WorkflowRequest):
    session_id = str(uuid.uuid4())
    print(f"[Router] Starting workflow execution | Session ID: {session_id} | Workflow: {payload.workflow_name}")

    workflow_file = os.path.join("src/workflow_service/workflow_templates", f"{payload.workflow_name}.yaml")
    if not os.path.exists(workflow_file):
        print(f"[ERROR] Workflow file not found: {workflow_file}")
        raise HTTPException(status_code=404, detail=f"Workflow '{payload.workflow_name}' not found")

    try:
        with open(workflow_file) as f:
            workflow_data = yaml.safe_load(f)
        workflow_def = None
        for wf in workflow_data.get("workflow_definitions", []):
            if wf["name"] == payload.workflow_name:
                workflow_def = wf
                break
        if not workflow_def:
            print(f"[ERROR] Workflow '{payload.workflow_name}' not found in workflow_definitions")
            raise HTTPException(status_code=404, detail=f"Workflow '{payload.workflow_name}' not found in definitions")
        print(f"[Router] Loaded workflow definition: {workflow_def}")
    except Exception as e:
        print(f"[ERROR] Failed to load workflow file | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load workflow definition")

    if not workflow_def.get("steps"):
        print(f"[Router] No steps found in workflow '{payload.workflow_name}'")
        raise HTTPException(status_code=400, detail="No steps found in workflow definition")

    state = WorkflowState(session_id=session_id)
    state.variables.update(payload.context)

    from .orchestrator import execute_workflow as orchestrator_execute_workflow

    try:
        state = await orchestrator_execute_workflow(state, workflow_def)
    except Exception as e:
        print(f"[ERROR] Workflow execution failed | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Workflow execution failed during step execution")

    print(f"[Router] Completed workflow execution | Steps Executed: {len(state.steps_executed)}")

    try:
       
        trace = ExecutionTraceModel(
            session_id=session_id,
            workflow_name=payload.workflow_name,
            steps_executed=state.steps_executed,
            status="success",
            timestamp=datetime.utcnow()
        )
        await trace.insert()
        print(f"[Router] Execution trace inserted for session {session_id}")
    except Exception as e:
        print(f"[ERROR] Failed to insert execution trace | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to save execution trace")

    aggregated_response = aggregate_workflow_results(state.steps_executed)
    return {"session_id": session_id, "status": "success", "response": aggregated_response}

from services.workflow_repository import get_workflow_by_name

@router.post("/execute_dynamic")
async def execute_dynamic_workflow(payload: WorkflowRequest):
    session_id = str(uuid.uuid4())
    print(f"[Router] Starting dynamic workflow execution | Session ID: {session_id} | Workflow: {payload.workflow_name}")

    try:
        workflow_def = await get_workflow_by_name(payload.workflow_name, payload.context.get("tenant"))
        print(f"[Router] Loaded dynamic workflow definition: {workflow_def}")
    except Exception as e:
        print(f"[ERROR] Failed to fetch workflow definition | Error: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))

    state = WorkflowState(session_id=session_id)
    state.variables.update(payload.context)

    from .orchestrator import execute_workflow as orchestrator_execute_workflow

    try:
        state = await orchestrator_execute_workflow(state, workflow_def)
    except Exception as e:
        print(f"[ERROR] Workflow execution failed | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Workflow execution failed during step execution")

    print(f"[Router] Completed dynamic workflow execution | Steps Executed: {len(state.steps_executed)}")

    try:
        trace = ExecutionTraceModel(
            session_id=session_id,
            workflow_name=payload.workflow_name,
            steps_executed=state.steps_executed,
            status="success",
            timestamp=datetime.utcnow()
        )
        await trace.insert()
        print(f"[Router] Execution trace inserted for session {session_id}")
    except Exception as e:
        print(f"[ERROR] Failed to insert execution trace | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to save execution trace")

    aggregated_response = aggregate_workflow_results(state.steps_executed)
    return {"session_id": session_id, "status": "success", "response": aggregated_response}

@router.get("/workflow/trace/{session_id}")
async def get_execution_trace(session_id: str):
    try:
        trace = await ExecutionTraceModel.find_one(ExecutionTraceModel.session_id == session_id)
        if not trace:
            raise HTTPException(status_code=404, detail=f"Execution trace for session '{session_id}' not found")

        return {
            "session_id": trace.session_id,
            "workflow_name": trace.workflow_name,
            "status": trace.status,
            "timestamp": trace.timestamp,
            "steps_executed": trace.steps_executed
        }

    except Exception as e:
        print(f"[ERROR] Failed to fetch execution trace | Session ID: {session_id} | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve execution trace")
