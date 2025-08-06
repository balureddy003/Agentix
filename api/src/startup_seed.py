import yaml
from models.schemas import Provider, RoutingPolicy, Tenant

async def seed_data():
    # Providers
    with open("src/llm_providers/providers.yaml") as f:
        providers_data = yaml.safe_load(f)["providers"]
    existing_providers = await Provider.find_all().to_list()
    existing_provider_names = {p.name for p in existing_providers}
    new_provider_names = {p["name"] for p in providers_data}

    # Delete removed providers
    for provider in existing_providers:
        if provider.name not in new_provider_names:
            await provider.delete()

    # Insert or Update providers
    for p in providers_data:
        existing = await Provider.find_one(Provider.name == p["name"])
        if existing:
            await existing.set(p)
        else:
            await Provider(**p).insert()

    # Routing Policies
    with open("src/model_context/routing.yaml") as f:
        routing_policies_data = yaml.safe_load(f)["routing_policies"]
    existing_policies = await RoutingPolicy.find_all().to_list()
    existing_task_types = {p.task_type for p in existing_policies}
    new_task_types = {p["task_type"] for p in routing_policies_data}

    # Delete removed policies
    for policy in existing_policies:
        if policy.task_type not in new_task_types:
            await policy.delete()

    # Insert or Update policies
    for p in routing_policies_data:
        existing = await RoutingPolicy.find_one(RoutingPolicy.task_type == p["task_type"])
        if existing:
            await existing.set(p)
        else:
            await RoutingPolicy(**p).insert()

    # Tenants
    with open("src/tenants/tenants.yaml") as f:
        tenants_data = yaml.safe_load(f)["tenants"]
    existing_tenants = await Tenant.find_all().to_list()
    existing_tenant_names = {t.name for t in existing_tenants}
    new_tenant_names = {t["name"] for t in tenants_data}

    # Delete removed tenants
    for tenant in existing_tenants:
        if tenant.name not in new_tenant_names:
            await tenant.delete()

    # Insert or Update tenants
    for t in tenants_data:
        existing = await Tenant.find_one(Tenant.name == t["name"])
        if existing:
            await existing.set(t)
        else:
            await Tenant(**t).insert()