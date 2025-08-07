from typing import Optional, Annotated
from pydantic import BaseModel
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


# Define your workflow state as a Pydantic model
class WorkflowState(BaseModel):
    text: str
    summary: Optional[str] = None
    verified: Optional[bool] = None


# Annotated state for LangGraph with memory checkpointing
WorkflowStateType = Annotated[WorkflowState, MemorySaver]


# Node: summarize
def summarize_node(state: WorkflowState) -> WorkflowState:
    state.summary = f"Summary of input: {state.text[:50]}..."
    return state


# Node: verify
def verify_node(state: WorkflowState) -> WorkflowState:
    if state.summary:
        state.verified = True
    return state


# Build DAG
workflow_dag = StateGraph(WorkflowStateType)
workflow_dag.add_node("summarize", summarize_node)
workflow_dag.add_node("verify", verify_node)
workflow_dag.set_entry_point("summarize")
workflow_dag.add_edge("summarize", "verify")
workflow_dag.add_edge("verify", END)

# Compile DAG
app_dag = workflow_dag.compile()


# Entrypoint function for invoking the DAG
def run_langgraph_dag(input_text: str) -> dict:
    state = WorkflowState(text=input_text)
    result = app_dag.invoke(state)
    return result.dict()