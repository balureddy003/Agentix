from fastapi import APIRouter, HTTPException
from models.schemas import WorkflowDefinition

router = APIRouter(prefix="/admin/workflows", tags=["Admin Workflows"])

@router.get("/")
async def list_workflows():
    return await WorkflowDefinition.find_all().to_list()

@router.get("/{name}")
async def get_workflow(name: str):
    workflow = await WorkflowDefinition.find_one(WorkflowDefinition.name == name)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow

@router.post("/")
async def create_workflow(workflow_data: WorkflowDefinition):
    existing = await WorkflowDefinition.find_one(WorkflowDefinition.name == workflow_data.name)
    if existing:
        raise HTTPException(status_code=400, detail="Workflow already exists")
    await workflow_data.insert()
    return {"status": "created"}

@router.put("/{name}")
async def update_workflow(name: str, workflow_data: WorkflowDefinition):
    workflow = await WorkflowDefinition.find_one(WorkflowDefinition.name == name)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    workflow.steps = workflow_data.steps
    workflow.updated_by = workflow_data.updated_by
    await workflow.save()
    return {"status": "updated"}

@router.delete("/{name}")
async def delete_workflow(name: str):
    workflow = await WorkflowDefinition.find_one(WorkflowDefinition.name == name)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    await workflow.delete()
    return {"status": "deleted"}