from fastapi import APIRouter
from models.schemas import LLMInvokeRequest
from services.mcp_router import resolve_provider
from services.llm_invoker import invoke_llm_with_fallback
from services.session_store import store_session_context
import uuid

router = APIRouter()

@router.post("/invoke")
async def llm_invoke(payload: LLMInvokeRequest):
    tenant = payload.tenant or "default"  # Fallback to 'default' if tenant is None
    try:
        preferred_provider, fallback_providers = await resolve_provider(payload.task_type, tenant)
    except ValueError as e:
        return {
            "session_id": None,
            "provider": None,
            "response": f"Error: {str(e)}"
        }

    response_text = await invoke_llm_with_fallback(preferred_provider, fallback_providers, payload.input_text)

    session_id = str(uuid.uuid4())
    await store_session_context(tenant, session_id, payload.task_type, payload.input_text, response_text)

    return {
        "session_id": session_id,
        "provider": preferred_provider,
        "response": response_text
    }