from beanie import PydanticObjectId
from src.models.schemas import WorkflowDefinition

async def get_workflow_by_name(name: str, tenant: str):
    workflow = await WorkflowDefinition.find_one({"name": name, "tenant": tenant})
    if not workflow:
        raise ValueError(f"Workflow '{name}' not found for tenant '{tenant}'")
    return workflow.definition  # Assumes workflow.definition is list of steps