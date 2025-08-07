from datetime import datetime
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

    # Context Data
    from models.schemas import ContextData

    with open("src/context_data/context.yaml") as f:
        context_data_entries = yaml.safe_load(f)["contexts"]
    existing_contexts = await ContextData.find_all().to_list()
    existing_context_keys = {c.tenant for c in existing_contexts}
    new_context_keys = {c["tenant"] for c in context_data_entries}

    # Delete removed context entries
    for context in existing_contexts:
        if context.tenant not in new_context_keys:
            await context.delete()

    # Insert or Update context entries
    for c in context_data_entries:
        existing = await ContextData.find_one(ContextData.tenant == c["tenant"])
        context_payload = {
            "tenant": c["tenant"],
            "variables": c["variables"],
            "updated_at": datetime.utcnow()
        }
        if existing:
            await existing.set(context_payload)
        else:
            await ContextData(**context_payload).insert()

    # Workflow Definitions
    from models.schemas import WorkflowDefinition

    with open("src/workflow_service/workflow_templates/conditional_workflow.yaml") as f:
        workflow_definitions_data = yaml.safe_load(f)["workflow_definitions"]
    existing_workflows = await WorkflowDefinition.find_all().to_list()
    existing_workflow_names = {w.name for w in existing_workflows}
    new_workflow_names = {w["name"] for w in workflow_definitions_data}

    # Delete removed workflow definitions
    for workflow in existing_workflows:
        if workflow.name not in new_workflow_names:
            await workflow.delete()

    # Insert or Update workflow definitions
    for w in workflow_definitions_data:
        existing = await WorkflowDefinition.find_one(WorkflowDefinition.name == w["name"])
        workflow_payload = {
            "name": w["name"],
            "description": w.get("description", "Default Description"),
            "steps": w["steps"],
            "created_by": w.get("created_by", "system"),
            "updated_by": w.get("updated_by", "system"),
            "updated_at": datetime.utcnow()
        }
        if existing:
            workflow_payload["created_at"] = existing.created_at
            await existing.set(workflow_payload)
        else:
            workflow_payload["created_at"] = datetime.utcnow()
            await WorkflowDefinition(**workflow_payload).insert()