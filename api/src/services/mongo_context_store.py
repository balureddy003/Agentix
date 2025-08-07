from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from models.schemas import Provider, RoutingPolicy, Tenant, AgentSession,ExecutionTrace,ContextData,WorkflowDefinition,WorkflowStepConfig,AgentContext,PersistentWorkflow,WorkflowExecutionLog
import os

mongo_client = None

async def init_mongo():
    global mongo_client
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    mongo_client = AsyncIOMotorClient(mongo_uri)
    await init_beanie(database=mongo_client.enterprise, document_models=[Provider, RoutingPolicy, Tenant, AgentSession,ExecutionTrace,ContextData,WorkflowDefinition,WorkflowStepConfig,AgentContext,PersistentWorkflow,WorkflowExecutionLog])

def get_mongo_client():
    return mongo_client