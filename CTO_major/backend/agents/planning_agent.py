
from services.planning_generator import (
    generate_project_plan,
    validate_project_plan
)
from services.task_assignment import assign_tasks_to_developers
from services.scheduling_optimizer import optimize_schedule
from models.cto_schemas import PlanningOutput, DeveloperTeam
from services.project_assessment import generate_project_assessment


def planning_agent(state):
    print("\n[Planning Agent] Started")

    try:
        # STEP 1: Get input data
        requirements = state.get("requirements")
        technology_rankings = state.get("technology_rankings")

        if not requirements:
            raise ValueError("Requirements are missing.")

        if not technology_rankings:
            raise ValueError("Technology rankings are missing.")

        constraints = state.get("project_constraints") or {}

        # STEP 2: Generate project plan
        project_plan = generate_project_plan(
            requirements,
            technology_rankings,
            constraints
        )

        if not project_plan:
            raise ValueError(
                "Project plan generation returned empty output."
            )

        # STEP 3: Pydantic structural validation
        validated_plan = PlanningOutput(
            **project_plan
        ).model_dump()

        print("[Planning Agent] Pydantic validation successful.")

        # STEP 4: Intelligent planning validation
        # validate_project_plan() returns the validated plan itself,
        # not a dictionary containing is_valid and issues.
        validated_plan = validate_project_plan(
            requirements,
            validated_plan
        )

        if not validated_plan:
            raise ValueError(
                "Intelligent planning validation returned an empty plan."
            )

        print("[Planning Agent] Intelligent validation completed.")

        project_plan = validated_plan

        # STEP 5: Get project tasks
        tasks = project_plan.get("project_tasks", [])

        if not tasks:
            raise ValueError("No project tasks generated.")

        # STEP 6: Developer assignment
        raw_developers = state.get("developers", [])

        if raw_developers:
            validated_team = DeveloperTeam(
                developers=raw_developers
            )

            assignment_result = assign_tasks_to_developers(
                tasks,
                validated_team.developers
            )

            assignment_map = {
                item["task_id"]: item
                for item in assignment_result.get("assignments", [])
            }

            for task in tasks:
                assignment = assignment_map.get(task["task_id"])

                if assignment:
                    task["assigned_developer"] = (
                        assignment["assigned_developer_name"]
                    )

                    task["assigned_developer_id"] = (
                        assignment["assigned_developer_id"]
                    )

                    task["assignment_reason"] = (
                        assignment["assignment_reason"]
                    )

            project_plan["developer_workload_hours"] = (
                assignment_result.get(
                    "developer_workload_hours", {}
                )
            )

            # STEP 7: Schedule optimization
            schedule_result = optimize_schedule(
                tasks,
                validated_team.developers
            )

            project_plan["scheduled_tasks"] = (
                schedule_result["scheduled_tasks"]
            )

            project_plan["total_project_duration_days"] = (
                schedule_result["total_project_duration_days"]
            )

            print(
                "[Planning Agent] Developer assignment "
                "and scheduling completed."
            )

        else:
            print(
                "[Planning Agent] No developer profiles provided."
            )
            print(
                "[Planning Agent] Tasks remain unassigned."
            )

        # STEP 8: Feasibility, risk and cost assessment
        project_assessment = generate_project_assessment(
            requirements=requirements,
            technology_rankings=technology_rankings,
            architecture=state.get("architecture", {}),
            project_plan=project_plan,
            constraints=constraints,
            developers=raw_developers
        )
        print("[Planning Agent] Feasibility, risk and cost assessment completed.")

        # STEP 9: Return the complete CTO result
        return {
            "project_plan": project_plan,
            "project_assessment": project_assessment,
            "planning_validation": {
                "is_valid": True,
                "issues": []
            },
            "current_agent": "planning_agent",
            "execution_status": "planning_completed"
        }

    except Exception as e:
        print("[Planning Agent] Error:", str(e))

        return {
            "errors": state.get("errors", []) + [str(e)],
            "current_agent": "planning_agent",
            "execution_status": "failed"
        }
