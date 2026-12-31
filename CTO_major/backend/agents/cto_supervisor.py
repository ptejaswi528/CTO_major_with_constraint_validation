from agents.requirement_agent import requirement_agent
from agents.technology_agent import technology_agent 
from agents.planning_agent import planning_agent 
def cto_supervisor(state):
    print("\n=====CTO SUPERVISOR STARTED=====")
    workflow_state=dict(state)
    workflow_state["errors"]=[]
    print("\n[Supervisor] Calling Requirement Agent...")
    result=requirement_agent(workflow_state)
    workflow_state.update(result)
    if result.get("execution_status")!="requirements_completed":
        print("[Supervisor] Requirement Agent failed.")
        return workflow_state 
    print("\n[Supervisor] Calling Technology Agent...")
    result=technology_agent(workflow_state)
    workflow_state.update(result)
    if result.get("execution_status")!="technology_completed":
        print("[Supervisor] Technology Agent failed.")
        return workflow_state 
    print("\n[Supervisor]Calling Planning Agent...")
    result=planning_agent(workflow_state)
    workflow_state.update(result)
    if result.get("execution_status")!="planning_completed":
        print("[Supervisor] Planning Agent failed.")
        return workflow_state 
    workflow_state["current_agent"]="cto_supervisor"
    workflow_state["execution_status"]="completed"
    print("\n========CTO SUPERVISOR COMPLETED========")
    return workflow_state
    
