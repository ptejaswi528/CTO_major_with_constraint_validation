from langgraph.graph import StateGraph,START,END
from graph.state import CTOState
from agents.requirement_agent import requirement_agent
from agents.technology_agent import technology_agent
from agents.architecture_agent import architecture_agent 
from agents.planning_agent import planning_agent   
def route_after_requirements(state):
    #print("\n[DEBUG] Requirement routing started")
    #print("[DEBUG] Current status:", state.get("execution_status"))

    if state.get("execution_status") == "requirements_completed":
        #print("[DEBUG] Routing to Technology Agent")
        return "technology"

    #print("[DEBUG] Routing to END")
    return "stop"
def route_after_technology(state):
   #print("\n[DEBUG] Technology routing started")
    #print("[DEBUG] Current status:", state.get("execution_status"))

    if state.get("execution_status") == "technology_completed":
        #sprint("[DEBUG] Routing to Planning Agent")
        return "architecture"

    #print("[DEBUG] Routing to END")
    return "stop"
def route_after_architecture(state):
    if state.get("execution_status")=="architecture_completed":
        return "planning"
    return "stop"
builder=StateGraph(CTOState)
builder.add_node("requirement",requirement_agent)
builder.add_node("technology",technology_agent)
builder.add_node("architecture",architecture_agent)
builder.add_node("planning",planning_agent)

builder.add_edge(START,"requirement")
builder.add_conditional_edges(
    "requirement",
    route_after_requirements,
    {
        "technology":"technology",
        "stop":END
    }
)
builder.add_conditional_edges(
    "technology",
    route_after_technology,
    {
        "architecture":"architecture",
        "stop":END
    }
)
builder.add_conditional_edges(
    "architecture",
    route_after_architecture,
    {
        "planning":"planning",
        "stop": END 
    }
)
builder.add_edge("planning",END)
cto_graph=builder.compile()
def run_cto_workflow(srs_text,developers=None,project_constraints=None):
    initial_state={
        "srs_text":srs_text,
        "developers":developers or [],
        "project_constraints": project_constraints or {},
        "errors":[]

    }
    result=cto_graph.invoke(initial_state)
    return result