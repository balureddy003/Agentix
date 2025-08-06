from models.schemas import RoutingPolicy, Tenant
from typing import Optional, List, Tuple
from beanie import PydanticObjectId

async def resolve_provider(task_type: str, tenant_name: str) -> Tuple[str, List[str]]:
    # Attempt to find the tenant
    tenant = await Tenant.find_one(Tenant.name == tenant_name)
    if not tenant:
        if tenant_name == "default":
            # Provide a dummy tenant object with required fields to prevent validation errors
            tenant = Tenant(
                id=PydanticObjectId(),
                name="default",
                environments=[],
                api_keys=[],
                roles=[]
            )
        else:
            raise ValueError(f"Tenant '{tenant_name}' not found")

    # Resolve routing policy
    policy = await RoutingPolicy.find_one(RoutingPolicy.task_type == task_type)
    if not policy:
        # Return dummy provider if no policy found
        return "dummy_provider", []

    return policy.preferred_provider, policy.fallback_providers