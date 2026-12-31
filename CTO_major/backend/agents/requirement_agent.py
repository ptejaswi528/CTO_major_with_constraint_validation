from services.llm_service import analyze_requirements 
from models.cto_schemas import RequirementOutput
from services.requirement_validator import validate_project_requirements
def validate_requirements(data):
    """Validate Gemini's requirement analysis output."""
    required_fields=[
        "project_name",
        "functional_requirements",
        "non_functional_requirements"
    ]
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing field: {field}")
    if not isinstance(data["functional_requirements"],list):
        raise ValueError("Functional requirements must be a list.")
    if not isinstance(data["non_functional_requirements"],list):
        raise ValueError("Non-functional reqirements must be a list.")
    for category in [
        "functional_requirements",
        "non_functional_requirements"
    ]:
        for item in data[category]:
            if not isinstance(item,dict):
                raise ValueError(f"Invalid item in{category}")
            if not item.get("id") or not item.get("description"):
                raise ValueError(f"Missing ID or description in {category}")
    return data
def requirement_agent(state):
    print("\n[Requirement Agent] Started")
    try:
        srs_text=state.get("srs_text","")
        if not srs_text.strip():
            raise ValueError("SRS text is empty.")
        result=analyze_requirements(srs_text)
        validated_result=validate_requirements(result)
        validated_result = RequirementOutput(**validated_result).model_dump()
        print("[Requirement Agent] Pydantic validation successful")
        print("[Requirement Agent] Starting intelligent validation...")
        validation_result = validate_project_requirements(validated_result)
        print("[Requirement Agent] Intelligent validation completed")
       
        print("[Requirement Agent] Analysis completed")
        return{
            "requirements": validated_result,
            "validation_result": validation_result,
            "current_agent": "requirement_agent",
            "execution_status": "requirements_completed"
        }
    except Exception as e:
        print("[Requirement Agent] Error",str(e))
        return{
            "errors":state.get("errors",[])+[str(e)],
            "current_agent":"requirement_agent",
            "execution_status":"failed"
        }
        