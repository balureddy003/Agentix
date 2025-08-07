# src/workflow_service/admin_routes.py
from fastapi import APIRouter, HTTPException
from models.workflow_definition import WorkflowDefinition
from beanie import PydanticObjectId
from typing import List

router = APIRouter(prefix="/admin/workflows", tags=["Admin Workflows"])

@router.get("/", response_model=List[WorkflowDefinition])
async def list_workflows():
    return await WorkflowDefinition.find_all().to_list()

@router.get("/{workflow_id}", response_model=WorkflowDefinition)
async def get_workflow(workflow_id: PydanticObjectId):
    workflow = await WorkflowDefinition.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow

@router.post("/", response_model=WorkflowDefinition)
async def create_workflow(payload: WorkflowDefinition):
    return await payload.insert()

@router.put("/{workflow_id}", response_model=WorkflowDefinition)
async def update_workflow(workflow_id: PydanticObjectId, payload: WorkflowDefinition):
    existing = await WorkflowDefinition.get(workflow_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Workflow not found")
    payload.id = workflow_id
    return await payload.replace()

@router.delete("/{workflow_id}")
async def delete_workflow(workflow_id: PydanticObjectId):
    workflow = await WorkflowDefinition.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    await workflow.delete()
    return {"message": "Workflow deleted"}
