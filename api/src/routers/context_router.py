from fastapi import APIRouter
from utils.context_provider import resolve_context_variables
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()
class ContextRefreshPayload(BaseModel):
    tenant: str
    runtime_context: Dict[str, Any]

@router.post("/context/refresh")
async def refresh_context(payload: ContextRefreshPayload):
    tenant = payload.tenant
    runtime_context = payload.runtime_context

    # Add your context refresh logic here
    print(f"Refreshing context for tenant: {tenant} with runtime_context: {runtime_context}")

    return {"detail": f"Context refreshed for tenant: {tenant}"}