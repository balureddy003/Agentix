from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from .orchestrator import WorkflowState, execute_step

import uuid
import yaml
import os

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
            workflow_def = yaml.safe_load(f)
        print(f"[Router] Loaded workflow definition: {workflow_def}")
    except Exception as e:
        print(f"[ERROR] Failed to load workflow file | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load workflow definition")

    state = WorkflowState(session_id=session_id)
    state.variables.update(payload.context)

    try:
        for step_config in workflow_def.get("steps", []):
            print(f"[Router] Executing Step: {step_config}")
            state = await execute_step(state, step_config)

            # Variable substitution for next steps
            for var_key, var_value in state.variables.items():
                placeholder = f"{{{{{var_key}}}}}"
                for key, val in step_config.items():
                    if isinstance(val, str) and placeholder in val:
                        step_config[key] = val.replace(placeholder, str(var_value))
    except Exception as e:
        print(f"[ERROR] Workflow execution failed at step {step_config} | Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Workflow execution failed during step execution")

    print(f"[Router] Completed workflow execution | Steps Executed: {len(state.steps_executed)}")

    try:
        from models.schemas import ExecutionTrace as ExecutionTraceModel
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

    return {"session_id": session_id, "status": "success", "steps": state.steps_executed}