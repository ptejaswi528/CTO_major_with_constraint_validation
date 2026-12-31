from services.dynamic_evaluator import evaluate_discovered_technologies
from services.technology_discovery import discover_technologies
from models.cto_schemas import TechnologyOutput
import time


def call_with_retry(function, *args, max_attempts=3):
    for attempt in range(1, max_attempts + 1):
        try:
            return function(*args)
        except Exception as exc:
            error = str(exc).upper()
            temporary = any(term in error for term in ["503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED"])
            if not temporary or attempt == max_attempts:
                raise
            time.sleep(attempt * 3)


def technology_agent(state):
    print("\\n[Technology Agent] Started")
    try:
        requirements = state.get("requirements")
        if not requirements:
            raise ValueError("Requirements are missing")
        normalized = {
            "project_name": requirements["project_name"],
            "functional_requirements": requirements["functional_requirements"],
            "non_functional_requirements": requirements["non_functional_requirements"],
        }
        discovery = call_with_retry(discover_technologies, normalized, "backend")
        if not discovery:
            raise ValueError("Technology discovery returned no results")
        evaluation = call_with_retry(evaluate_discovered_technologies, normalized, discovery)
        if not evaluation.get("rankings"):
            raise ValueError("Technology evaluation returned no rankings.")
        validated = TechnologyOutput(rankings=evaluation["rankings"])
        evaluation["rankings"] = [item.model_dump() for item in validated.rankings]
        return {
            "technology_discovery": discovery,
            "technology_rankings": evaluation,
            "current_agent": "technology_agent",
            "execution_status": "technology_completed",
        }
    except Exception as exc:
        print("[Technology Agent] Error:", str(exc))
        return {"errors": state.get("errors", []) + [str(exc)], "current_agent": "technology_agent", "execution_status": "failed"}
