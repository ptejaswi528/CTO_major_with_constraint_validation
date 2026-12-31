from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from typing import List, Optional
from pydantic import BaseModel, Field

class RequirementItem(BaseModel):
    id: str
    description: str
    priority: Optional[str] = "Medium"
    acceptance_criteria: List[str] = Field(default_factory=list)


class RequirementOutput(BaseModel):
    project_name: str
    functional_requirements: List[RequirementItem]
    non_functional_requirements: List[RequirementItem]


class TechnologyRanking(BaseModel):
    tech: str
    score: float = Field(ge=0, le=100)
    explanation: Optional[str] = ""
    strengths: List[str] = Field(default_factory=list)
    tradeoffs: List[str] = Field(default_factory=list)
    best_fit: Optional[str] = ""
    ratings: Dict[str, float] = Field(default_factory=dict)
    requirement_fit: List[str] = Field(default_factory=list)


class TechnologyOutput(BaseModel):
    rankings: List[TechnologyRanking]

class ProjectTask(BaseModel):
    task_id: str
    title: str
    description: str
    related_requirement: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    priority: str = "Medium"
    estimated_duration_days: int = Field(gt=0)
    assigned_developer: str = "Unassigned"
    assigned_developer_id: Optional[str] = None
    assignment_reason: Optional[str] = None
    dependencies: List[str] = Field(default_factory=list)
    deliverables: List[str] = Field(default_factory=list)
    status: str = "To Do"


class DevelopmentPhase(BaseModel):
    phase: str
    duration: str
    tasks: List[str]
    deliverables: List[str]

class ProjectTask(BaseModel):
    task_id: str
    title: str
    description: str
    related_requirement: str
    required_skills: List[str]
    priority: str
    estimated_duration_days: int
    assigned_developer: str = "Unassigned"
    dependencies: List[str] = []
    deliverables: List[str] = []
    status: str = "To Do"
class PlanningOutput(BaseModel):
    project_name: str
    recommended_technology: str
    development_phases: List[DevelopmentPhase]
    milestones: List[str]
    testing_strategy: List[str]
    deployment_plan: List[str]
    project_tasks: List[ProjectTask]



class DeveloperProfile(BaseModel):
    developer_id: str
    name: str
    skills: List[str]
    experience_level: str
    availability_hours_per_day: float = Field(gt=0, le=24)


class DeveloperTeam(BaseModel):
    developers: List[DeveloperProfile] = Field(min_length=1)


class TaskAssignment(BaseModel):
    task_id: str
    assigned_developer_id: str
    assigned_developer_name: str
    assignment_reason: str

