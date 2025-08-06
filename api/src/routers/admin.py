from fastapi import APIRouter
from models.schemas import Provider, RoutingPolicy, Tenant

router = APIRouter()

@router.get("/providers")
async def list_providers():
    return await Provider.find_all().to_list()

@router.get("/routing-policies")
async def list_routing_policies():
    return await RoutingPolicy.find_all().to_list()

@router.get("/tenants")
async def list_tenants():
    return await Tenant.find_all().to_list()