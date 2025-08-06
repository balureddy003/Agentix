from datetime import datetime

async def store_session_context(tenant: str, session_id: str, task_type: str, input_text: str, response_text: str):
    from models.schemas import AgentSession  # Lazy import inside function
    session = AgentSession(
        tenant=tenant,
        session_id=session_id,
        task_type=task_type,
        input_text=input_text,
        response_text=response_text,
        timestamp=datetime.utcnow()
    )
    await session.insert()