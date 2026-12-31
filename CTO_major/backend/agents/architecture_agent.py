
from services.architecture_generator import generate_architecture
from services.database_schema_generator import generate_database_schema
from services.mermaid_generator import generate_mermaid_diagrams
from services.er_diagram_generator import generate_er_diagram


def architecture_agent(state):
    print("\n[Architecture Agent] Started")

    try:
        requirements = state.get("requirements", {})
        tech_rankings = state.get("tech_rankings", [])

        # Generate architecture
        architecture = generate_architecture(
            requirements,
            tech_rankings
        )

        # Generate database schema
        database_schema = generate_database_schema(
            requirements,
            architecture
        )

        # Generate three architecture diagrams
        diagrams = generate_mermaid_diagrams(architecture)

        # Generate ER diagram
        er_diagram = generate_er_diagram(database_schema)

        print("[Architecture Agent] Completed successfully")

        return {
            "architecture": architecture,
            "database_schema": database_schema,
            "diagrams": diagrams,
            "er_diagram": er_diagram,
            "execution_status": "architecture_completed"
        }

    except Exception as e:
        print(f"[Architecture Agent] Error: {str(e)}")

        return {
            "errors": [f"Architecture Agent: {str(e)}"],
            "execution_status": "architecture_failed"
        }
