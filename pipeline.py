from langgraph.graph import StateGraph, END
from schema import PipelineState
from agents import researcher_agent, db_analyst_agent, communicator_agent

def self_healing_node(state: PipelineState) -> dict:
    """Corrects an invalid/empty query to a standard default and increments retry count."""
    print(f"\n[Self-Healing Node] Empty/invalid market data detected for query '{state['ticker']}'.")
    fallback = "MSFT"
    print(f"[Self-Healing Node] Auto-correcting ticker query to fallback: '{fallback}' and retrying once...")
    return {
        "ticker": fallback,
        "retry_count": state["retry_count"] + 1,
        "status_message": f"Self-healing active: fallback to {fallback}."
    }

def validate_research_data(state: PipelineState) -> str:
    """Evaluates the researcher's output and determines routing."""
    data = state.get("research_data")
    if data and len(data) > 0:
        return "db_analyst"
    
    # Self-healing routing
    if state["retry_count"] < 1:
        return "self_healing"
    else:
        print("\n[Orchestrator] Self-healing attempt already exhausted. Pipeline halted.")
        return "fail_end"

def build_pipeline():
    """Builds and compiles the multi-agent orchestration graph."""
    workflow = StateGraph(PipelineState)
    
    # Register agents and self-healing nodes
    workflow.add_node("researcher", researcher_agent)
    workflow.add_node("self_healing", self_healing_node)
    workflow.add_node("db_analyst", db_analyst_agent)
    workflow.add_node("communicator", communicator_agent)
    
    # Define Entry Point
    workflow.set_entry_point("researcher")
    
    # Orchestrate flows with conditional evaluation
    workflow.add_conditional_edges(
        "researcher",
        validate_research_data,
        {
            "db_analyst": "db_analyst",
            "self_healing": "self_healing",
            "fail_end": END
        }
    )
    
    # Self-healing loop back to research
    workflow.add_edge("self_healing", "researcher")
    
    # Proceed to DB Analyst and Communicator linearly
    workflow.add_edge("db_analyst", "communicator")
    workflow.add_edge("communicator", END)
    
    return workflow.compile()
