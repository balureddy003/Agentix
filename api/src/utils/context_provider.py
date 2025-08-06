from motor.motor_asyncio import AsyncIOMotorClient
from utils.placeholder_resolver import resolve_placeholders

MONGO_URI = "mongodb://localhost:27017"
client = AsyncIOMotorClient(MONGO_URI)
db = client["agentix"]
context_collection = db["context_data"]

async def inject_context_variables(tenant: str) -> dict:
    """
    Load context variables for a tenant from MongoDB.
    """
    context_doc = await context_collection.find_one({"tenant": tenant})
    if not context_doc:
        return {}
    return context_doc.get("variables", {})

async def resolve_context_variables(tenant: str, runtime_context: dict) -> dict:
    """
    Merge DB context variables with runtime context and resolve placeholders.
    """
    db_variables = await inject_context_variables(tenant)
    combined_context = {**db_variables, **runtime_context}

    # Resolve placeholders recursively if any
    resolved_context = {}
    for key, value in combined_context.items():
        if isinstance(value, str):
            resolved_context[key] = resolve_placeholders(value, combined_context)
        else:
            resolved_context[key] = value
    return resolved_context