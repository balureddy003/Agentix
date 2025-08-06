from src.database import ContextCollection  # Beanie model

async def get_context_variables(tenant: str, runtime_context: dict) -> dict:
    context_doc = await ContextCollection.find_one({"tenant": tenant})
    if not context_doc:
        print(f"[Context Service] No context found for tenant: {tenant}")
        return {}
    resolved_context = context_doc.runtime_context or {}
    # You can enhance here with runtime_context (session_id, etc.) logic if needed
    return resolved_context