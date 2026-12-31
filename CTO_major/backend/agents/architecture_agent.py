from services.database_schema_generator import generate_database_schema
from services.mermaid_generator import generate_mermaid_diagrams
from services.er_diagram_generator import generate_er_diagram
from services.architecture_generator import generate_architecture
def architecture_agent(state):
    print("\n[Architecture Agent] Started")
    try:
        requirements=state.get("requirements")
        technology_rankings=state.get("technology_rankings")
        if not requirements:
            raise ValueError("Requirements are missing.")
        if not technology_rankings:
            raise ValueError("Technology rankings are missing. ")
        architecture=generate_architecture(
            requirements,
            technology_rankings 
        )
        database_schema=generate_database_schema(
            requirements,
            architecture
        )
        architecture_diagrams=generate_mermaid_diagrams(
            architecture 
        )
        er_diagram=generate_er_diagram(
            database_schema
        )
        diagrams={
            "architecture": architecture_diagrams,
            "er_diagram":er_diagram 
        }
        print("[Architecture Agent] Completed successfully")
        return{
            "architecture": architecture,
            "database_schema":database_schema,
            "diagrams":diagrams,
            "current_agent": "architecture",
            "execution_status":"architecture_completed"
        }
    except Exception as e:
        print(f"[Architecture Agent] Error: {str(e)}")
        return{
            "current_agent":"architecture",
            "execution_status":"failed",
            "errors":state.get("errors",[])+[
                f"Architecture Agent:{str(e)}"
            ]
        }
