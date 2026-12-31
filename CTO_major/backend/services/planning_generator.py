
import json
import time
from google import genai
from config import Config

client = genai.Client(api_key=Config.GEMINI_API_KEY)
def validate_project_plan(requirements, plan):
    required_fields = [
        "project_name",
        "recommended_technology",
        "development_phases",
        "milestones",
        "testing_strategy",
        "deployment_plan",
        "project_tasks"
    ]

    for field in required_fields:
        if field not in plan:
            raise ValueError(f"Missing plan field: {field}")

    tasks = plan["project_tasks"]

    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Project tasks are empty or invalid.")

    task_ids = []

    for task in tasks:
        required_task_fields = [
            "task_id",
            "title",
            "description",
            "related_requirement",
            "required_skills",
            "priority",
            "estimated_duration_days",
            "dependencies",
            "status"
        ]

        for field in required_task_fields:
            if field not in task:
                raise ValueError(
                    f"Task {task.get('task_id', 'unknown')} "
                    f"is missing {field}."
                )

        task_ids.append(task["task_id"])

        if not isinstance(task["estimated_duration_days"], int):
            raise ValueError("Task duration must be an integer.")

        if task["estimated_duration_days"] <= 0:
            raise ValueError("Task duration must be positive.")

        if task["priority"] not in ["High", "Medium", "Low"]:
            raise ValueError("Invalid task priority.")

        if not isinstance(task["required_skills"], list) or not task["required_skills"]:
            raise ValueError("Every task must have relevant skills.")

    if len(task_ids) != len(set(task_ids)):
        raise ValueError("Duplicate task IDs found.")

    valid_ids = set(task_ids)

    for task in tasks:
        

        for dependency in task.get("dependencies", []):
            if dependency not in valid_ids:
                raise ValueError(f"Unknown dependency: {dependency}")

            if dependency == task["task_id"]:
                raise ValueError("A task cannot depend on itself.")

    # Detect circular dependencies.
    graph = {
        task["task_id"]: task.get("dependencies", [])
        for task in tasks
    }

    visiting = set()
    visited = set()

    def check_cycle(task_id):
        if task_id in visiting:
            raise ValueError("Circular task dependencies detected.")

        if task_id in visited:
            return

        visiting.add(task_id)

        for dependency in graph[task_id]:
            check_cycle(dependency)

        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in task_ids:
        check_cycle(task_id)
        # Check requirement coverage without making incomplete mapping fatal.
    requirement_ids = set()

    for key in ["functional_requirements", "non_functional_requirements"]:
        for item in requirements.get(key, []):
            if isinstance(item, dict) and item.get("id"):
                requirement_ids.add(item["id"])

    covered = set()

    for task in tasks:
        related = task.get("related_requirements", [])

        if isinstance(related, str):
            related = [related]

        single = task.get("related_requirement")

        if isinstance(single, str):
            related.append(single)
        elif isinstance(single, list):
            related.extend(single)

        for requirement_id in related:
            if requirement_id in requirement_ids:
                covered.add(requirement_id)

    missing = requirement_ids - covered

    if missing:
        print(
            "[Planning Generator] Coverage warning:",
            len(missing),
            "requirements not explicitly mapped to tasks."
        )

    print(
        f"[Planning Generator] Requirement coverage: "
        f"{len(covered)}/{len(requirement_ids)}"
    )
    
    print("[Planning Generator] Intelligent plan validation successful.")
    return plan
def generate_project_plan(requirements, technology_rankings,constraints=None):

    prompt = f"""
You are a senior technical project manager responsible for
creating production-ready software development roadmaps.

PROJECT REQUIREMENTS:
{json.dumps(requirements, indent=2)}

TECHNOLOGY RECOMMENDATIONS:
{json.dumps(technology_rankings, indent=2)}

PROJECT CONSTRAINTS (respect these when estimating phases and tasks):
{json.dumps(constraints or {}, indent=2)}

YOUR OBJECTIVE:
Create a comprehensive implementation plan specifically
for the project described above.

TASK GENERATION RULES:

1. Do not limit the plan to 5 or 6 tasks.
2. Generate approximately 15-25 meaningful tasks,
   adjusting the count to actual project complexity.
3. Break every major functional requirement into
   smaller implementable tasks.
4. Include separate tasks for:
   - Requirement clarification and architecture
   - Database design
   - Backend implementation
   - Frontend implementation
   - Authentication and authorization
   - Business logic
   - API integration
   - Error handling
   - Testing
   - Security validation
   - Performance testing
   - Deployment
5. Include non-functional requirements as actual tasks.
6. Do not include irrelevant technologies or services.
7. Do not assume Redis, Celery, microservices or cloud
   infrastructure unless justified by the requirements.
8. Each task must explain WHAT to implement and WHY.
9. Include realistic dependencies and task deliverables.
10. Do not create duplicate or generic tasks.
11. Respect the stated budget, deadline and team size where provided.
12. If constraints conflict with the requested scope, identify the trade-off in milestones or testing strategy; do not silently remove requirements.

PROJECT PHASES:

Organize tasks into logical development phases.
Each phase must contain:
- Phase name
- Estimated duration
- Actual tasks
- Expected deliverables

TASK ESTIMATION:

Estimate effort according to implementation complexity.
Do not give every task the same duration.
Include realistic integration and testing effort.

DEPENDENCIES:

Use task IDs.
Do not create circular dependencies.

Return ONLY valid JSON:

{{
  "project_name": "string",
  "recommended_technology": "string",
  "development_phases": [
    {{
      "phase": "string",
      "duration": "string",
      "tasks": ["TASK001"],
      "deliverables": ["string"]
    }}
  ],
  "milestones": ["string"],
  "testing_strategy": ["string"],
  "deployment_plan": ["string"],
  "project_tasks": [
    {{
      "task_id": "TASK001",
      "title": "Specific implementation task",
      "description": "Detailed implementation explanation",
      "related_requirement": "FR1",
      "required_skills": ["Python", "SQL"],
      "priority": "High",
      "estimated_duration_days": 3,
      "assigned_developer": "Unassigned",
      "dependencies": [],
      "deliverables": ["string"],
      "status": "To Do"
    }}
  ]
}}

Return a complete project-specific plan, not a generic template.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            plan = json.loads(response.text)
            
            plan = validate_project_plan(
    requirements,
    plan
)
            required_fields = [
                "project_name",
                "recommended_technology",
                "development_phases",
                "milestones",
                "testing_strategy",
                "deployment_plan",
                "project_tasks"
            ]

            for field in required_fields:
                if not plan.get(field):
                    raise ValueError(f"Missing or empty field: {field}")

            tasks = plan["project_tasks"]

            if len(tasks) < 8:
                raise ValueError(
                    "Insufficient task breakdown. Generate more detailed tasks."
                )

            task_ids = [task["task_id"] for task in tasks]

            if len(task_ids) != len(set(task_ids)):
                raise ValueError("Duplicate task IDs.")

            for task in tasks:
                if task["estimated_duration_days"] <= 0:
                    raise ValueError("Invalid task duration.")

                if task["priority"] not in ["High", "Medium", "Low"]:
                    raise ValueError("Invalid task priority.")

                for dependency in task.get("dependencies", []):
                    if dependency not in task_ids:
                        raise ValueError("Invalid task dependency.")

            return plan

        except Exception as e:
            print(f"[Planning Generator] Attempt {attempt + 1} failed: {e}")

            if attempt == 2:
                raise

            time.sleep(2 ** (attempt + 1))
def generate_adaptive_project_plan(
    requirements,
    original_plan,
    technology_decision,
    architecture_decision,
    feature_tradeoffs,
    constraints,
    phase_impact
):
    prompt = f"""
You are an expert Virtual CTO and adaptive project manager.

Generate a REVISED project plan based on changed constraints
and the CTO decisions.

REQUIREMENTS:
{json.dumps(requirements, indent=2)}

ORIGINAL PROJECT PLAN:
{json.dumps(original_plan, indent=2)}

TECHNOLOGY DECISION:
{json.dumps(technology_decision, indent=2)}

ARCHITECTURE DECISION:
{json.dumps(architecture_decision, indent=2)}

FEATURE TRADEOFFS:
{json.dumps(feature_tradeoffs, indent=2)}

NEW CONSTRAINTS:
{json.dumps(constraints, indent=2)}

PHASE IMPACT:
{json.dumps(phase_impact, indent=2)}

Generate a complete revised plan using this exact JSON structure:

{{
    "project_name": "string",
    "recommended_technology": "string",
    "development_phases": [
        {{
            "phase": "string",
            "duration": "string",
            "tasks": [],
            "deliverables": []
        }}
    ],
    "milestones": [],
    "testing_strategy": [],
    "deployment_plan": [],
    "project_tasks": [
        {{
            "task_id": "TASK001",
            "title": "string",
            "description": "string",
            "related_requirement": "FR1",
            "required_skills": [],
            "priority": "High",
            "estimated_duration_days": 3,
            "assigned_developer": "Unassigned",
            "dependencies": [],
            "status": "To Do"
        }}
    ]
}}

IMPORTANT RULES:

1. Preserve original task IDs wherever tasks remain.
2. Preserve requirement IDs.
3. Prioritize the features in the prioritize list.
4. Simplify features in the simplify list.
5. Exclude postponed features from the immediate implementation plan.
6. Adapt technology and architecture to the CTO decisions.
7. Respect the new deadline and budget.
8. Do not artificially reduce task durations.
9. Do not invent developer assignments.
10. Keep assigned_developer as "Unassigned".
11. Dependencies must reference existing task IDs.
12. Include analysis, design, development, testing and deployment.
13. Generate realistic phases, milestones and deliverables.
14. Return valid JSON only.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            revised_plan = json.loads(response.text)

            required_fields = [
                "project_name",
                "recommended_technology",
                "development_phases",
                "milestones",
                "testing_strategy",
                "deployment_plan",
                "project_tasks"
            ]

            for field in required_fields:
                if field not in revised_plan:
                    raise ValueError(
                        f"Missing revised plan field: {field}"
                    )

            if not revised_plan["project_tasks"]:
                raise ValueError("Revised project tasks are empty.")

            task_ids = [
                task["task_id"]
                for task in revised_plan["project_tasks"]
            ]

            if len(task_ids) != len(set(task_ids)):
                raise ValueError("Duplicate task IDs found.")

            for task in revised_plan["project_tasks"]:
                if int(task["estimated_duration_days"]) <= 0:
                    raise ValueError("Task duration must be positive.")

                if task.get("assigned_developer") != "Unassigned":
                    raise ValueError("Unexpected developer assignment.")

                for dependency in task.get("dependencies", []):
                    if dependency not in task_ids:
                        raise ValueError(
                            f"Unknown dependency: {dependency}"
                        )

            print("[Adaptive Planner] Validation successful.")
            return revised_plan

        except Exception:
            if attempt == 2:
                raise

            time.sleep(2 ** (attempt + 1))


