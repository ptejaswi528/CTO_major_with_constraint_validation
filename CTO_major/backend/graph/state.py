from typing import TypedDict,Optional,List,Dict,Any 
class CTOState(TypedDict,total=False):
    srs_text: str 
    requirements: Dict[str,Any]
    technology_discovery:Dict[str,Any]
    technology_rankings: Dict[str,Any]
    project_plan: Dict[str,Any]
    project_constraints: Dict[str,Any]
    project_assessment: Dict[str,Any]
    architecture: Dict[str,Any]
    developers:List[Dict[str,Any]]
    current_agent: str 
    execution_status: str 
    errors: List[str]
    database_schema: Dict[str, Any]
    diagrams: Dict[str, Any]
    validation_result: Dict[str, Any]