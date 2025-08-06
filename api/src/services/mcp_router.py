from models.schemas import RoutingPolicy, Tenant
from typing import Optional, List, Tuple

async def resolve_provider(task_type: str, tenant_name: str) -> Tuple[str, List[str]]:
    # Find tenant-specific override (future enhancement)
    tenant = await Tenant.find_one(Tenant.name == tenant_name)
    if not tenant:
        raise ValueError(f"Tenant '{tenant_name}' not found")

    # Resolve routing policy
    policy = await RoutingPolicy.find_one(RoutingPolicy.task_type == task_type)
    if not policy:
        raise ValueError(f"No routing policy found for task_type '{task_type}'")

    return policy.preferred_provider, policy.fallback_providers