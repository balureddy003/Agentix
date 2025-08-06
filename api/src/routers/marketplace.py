from fastapi import APIRouter
from services.mongo_context_store import get_collection

router = APIRouter()

@router.get("/assets")
async def list_marketplace_assets(asset_type: str = None):
    query = {"type": asset_type} if asset_type else {}
    return list(get_collection("marketplace_assets").find(query, {"_id": 0}))

@router.post("/assets")
async def publish_marketplace_asset(asset: dict):
    get_collection("marketplace_assets").insert_one(asset)
    return {"status": "published"}