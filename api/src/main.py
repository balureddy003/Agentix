from fastapi import FastAPI
from services.mongo_context_store import init_mongo
from startup_seed import seed_data
from routers import admin, llm_invoke
from contextlib import asynccontextmanager
from pydantic import BaseModel
from workflow_service.routers import router as workflow_router
from routers import context_router
from workflow_service import registry

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_mongo()
    print("MongoDB & Beanie initialized")
    await seed_data()
    yield  # The app will not start serving requests until this completes

app = FastAPI(lifespan=lifespan,title="Agentix API Platform",
    description="End-to-End Agentix API Orchestration Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc")
app.include_router(admin.router, prefix="/admin")
app.include_router(llm_invoke.router, prefix="/llm")
app.include_router(workflow_router, prefix="/workflow")
app.include_router(context_router.router, prefix="/api")

@app.get("/")
async def root():
    return {"status": "Service 1 API is Running"}