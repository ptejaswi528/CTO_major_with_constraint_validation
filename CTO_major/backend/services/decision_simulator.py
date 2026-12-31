
import os
import json

from google import genai
from dotenv import load_dotenv

from services.planning_generator import generate_adaptive_project_plan

load_dotenv()


def simulate_project_decision(baseline, constraints):

    if not baseline:
        raise ValueError("Baseline CTO analysis is required.")

    requirements = baseline.get("requirements", {})
    technology_rankings = baseline.get("technology_rankings", {})
    architecture = baseline.get("architecture", {})
    project_plan = baseline.get("project_plan", {})

    if not project_plan:
        raise ValueError("Baseline project plan is missing.")

    developers = int(constraints.get("developers", 1))
    deadline_days = int(constraints.get("deadline_days", 60))
    budget = constraints.get("budget", "Not specified")

    if developers < 1 or deadline_days < 1:
        raise ValueError("Developers and deadline must be positive.")

    tasks = project_plan.get("project_tasks", [])
    phases = project_plan.get("development_phases", [])

    if not tasks:
        raise ValueError("Baseline project tasks are missing.")

    # Calculate original project effort.
    total_effort_days = sum(
        max(1, int(task.get("estimated_duration_days", 1)))
        for task in tasks
    )

    hours_per_day = 6

    available_capacity_hours = (
        developers * deadline_days * hours_per_day
    )

    estimated_effort_hours = total_effort_days * hours_per_day

    capacity_utilization = (
        estimated_effort_hours / available_capacity_hours
    ) * 100

    capacity_gap_hours = max(
        0,
        estimated_effort_hours - available_capacity_hours
    )

    if capacity_utilization <= 100:
        feasibility = "Potentially Feasible"
    elif capacity_utilization <= 130:
        feasibility = "High Risk"
    else:
        feasibility = "Not Feasible Without Changes"

    # Generate CTO decision analysis.
    prompt = f"""
You are an experienced Virtual CTO and software project decision expert.

Analyze the impact of changing project constraints.

BASELINE REQUIREMENTS:
{json.dumps(requirements, indent=2)}

BASELINE TECHNOLOGY RANKINGS:
{json.dumps(technology_rankings, indent=2)}

BASELINE ARCHITECTURE:
{json.dumps(architecture, indent=2)}

BASELINE PROJECT PLAN:
{json.dumps(project_plan, indent=2)}

NEW CONSTRAINTS:
Developers: {developers}
Deadline: {deadline_days} days
Budget: {budget}

CAPACITY METRICS:
Estimated effort: {total_effort_days} developer-days
Available capacity: {available_capacity_hours} hours
Estimated effort: {estimated_effort_hours} hours
Capacity utilization: {capacity_utilization:.2f}%
Capacity shortage: {capacity_gap_hours} hours
Initial capacity feasibility: {feasibility}

INSTRUCTIONS:

1. Start with a direct verdict: can this project be delivered under the new constraints, and why?
2. Compare baseline assumptions with the changed team size, deadline and budget.
3. Use the calculated capacity figures. Explain that the estimate assumes 6 productive hours per developer per working day and is a planning approximation, not a guarantee.
4. Identify the specific phases, task IDs and requirement IDs most affected.
5. Separate essential scope from optional scope. Never silently remove a requirement.
6. For each feature trade-off, explain the user/business impact of prioritizing, simplifying or postponing it.
7. Reevaluate technology only when the changed constraints materially affect the choice. Do not switch technology for novelty.
8. Explain architecture changes in terms of delivery effort, operational burden and future maintainability.
9. Identify technical, schedule, budget and resource risks with actionable mitigations.
10. Do not invent technology evaluation scores, budget amounts or benchmark data.
11. Preserve original task IDs and requirement IDs wherever possible.
12. Do not artificially reduce task estimates to make the deadline appear feasible.
13. If information is insufficient (for example, exact budget or team skills), state the uncertainty and ask a focused question.
14. Make the final CTO decision consistent with the calculated capacity result.

Return ONLY valid JSON:

{{
    "impact_summary": "2-4 sentence project-specific executive summary",
    "key_changes": ["Concrete change from the baseline plan"],
    "feasibility_assessment": {{
        "status": "Feasible / High Risk / Not Feasible",
        "reason": "Explain the capacity calculation and major constraints",
        "confidence": "High / Medium / Low",
        "assumptions": ["Explicit planning assumption"]
    }},

    "technology_impact": {{
        "current_technology": "Existing technology",
        "recommendation": "Keep / Modify / Replace",
        "alternative_technologies": [],
        "reason": "Explanation",
        "advantages": [],
        "disadvantages": []
    }},

    "architecture_impact": {{
        "current_architecture": "Existing architecture",
        "recommendation": "Keep / Simplify / Change",
        "suggested_architecture": "Recommended architecture",
        "reason": "Explanation",
        "advantages": [],
        "disadvantages": []
    }},

    "phase_impact": [
        {{
            "phase": "Phase name",
            "impact": "Impact",
            "recommendation": "Recommended change"
        }}
    ],

    "feature_tradeoffs": {{
        "prioritize": [],
        "simplify": [],
        "postpone": []
    }},

    "risks": [
        {{
            "risk": "Risk description",
            "severity": "High / Medium / Low",
            "mitigation": "Mitigation"
        }}
    ],

    "recommended_actions": [{{"priority":"Now / Next / Later", "action":"Specific action", "reason":"Why this action matters"}}],
    "questions_for_project_owner": ["Missing decision that materially affects the plan"],
    "cto_decision": "Final CTO recommendation with a clear go / revise / renegotiate decision"
}}

Use only information supported by the supplied project.
"""

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    decision = json.loads(response.text)
    if not isinstance(decision, dict) or not decision.get("feasibility_assessment"):
        raise ValueError("Simulator returned an incomplete decision analysis.")
    decision.setdefault("key_changes", [])
    decision.setdefault("questions_for_project_owner", [])
    decision.setdefault("recommended_actions", [])
    decision.setdefault("risks", [])
    decision.setdefault("phase_impact", [])
    decision.setdefault("technology_impact", {
        "current_technology": "Existing recommended stack",
        "recommendation": "Keep",
        "alternative_technologies": [],
        "reason": "The model did not identify a justified technology change under the supplied constraints.",
        "advantages": [],
        "disadvantages": [],
    })
    decision.setdefault("architecture_impact", {
        "current_architecture": "Existing project architecture",
        "recommendation": "Keep",
        "suggested_architecture": "Continue with the current architecture",
        "reason": "No evidence-supported architecture change was returned.",
        "advantages": [],
        "disadvantages": [],
    })
    if not isinstance(decision.get("technology_impact"), dict):
        decision["technology_impact"] = {
            "current_technology": "Existing recommended stack", "recommendation": "Keep",
            "alternative_technologies": [],
            "reason": "No evidence-supported technology change was identified.",
            "advantages": [], "disadvantages": [],
        }
    if not isinstance(decision.get("architecture_impact"), dict):
        decision["architecture_impact"] = {
            "current_architecture": "Existing project architecture", "recommendation": "Keep",
            "suggested_architecture": "Continue with the current architecture",
            "reason": "No evidence-supported architecture change was returned.",
            "advantages": [], "disadvantages": [],
        }
    if not isinstance(decision.get("feature_tradeoffs"), dict):
        decision["feature_tradeoffs"] = {"prioritize": [], "simplify": [], "postpone": []}
    for key in ("prioritize", "simplify", "postpone"):
        decision["feature_tradeoffs"].setdefault(key, [])
    if not isinstance(decision.get("feasibility_assessment"), dict):
        decision["feasibility_assessment"] = {"status": feasibility, "reason": "See calculated capacity metrics for the initial feasibility estimate."}

    # Generate an actual revised project plan.
    print("\n[Adaptive Planner] Generating revised project plan...")

    revised_plan = generate_adaptive_project_plan(
        requirements=requirements,
        original_plan=project_plan,
        technology_decision=decision["technology_impact"],
        architecture_decision=decision["architecture_impact"],
        feature_tradeoffs=decision["feature_tradeoffs"],
        constraints={
            "developers": developers,
            "deadline_days": deadline_days,
            "budget": budget
        },
        phase_impact=decision["phase_impact"]
    )

    print("[Adaptive Planner] Revised project plan generated.")

    return {
        "scenario": {
            "developers": developers,
            "deadline_days": deadline_days,
            "budget": budget
        },

        "baseline_metrics": {
            "total_tasks": len(tasks),
            "total_phases": len(phases),
            "estimated_effort_days": total_effort_days,
            "estimated_effort_hours": estimated_effort_hours
        },

        "capacity_analysis": {
            "calculation_basis": "6 productive hours per developer per working day; estimates are indicative and depend on task estimates and actual availability.",
            "available_capacity_hours": available_capacity_hours,
            "capacity_utilization_percent": round(
                capacity_utilization, 2
            ),
            "capacity_shortage_hours": capacity_gap_hours,
            "feasibility": feasibility
        },

        "decision_analysis": decision,

        # Preserve original plan.
        "baseline_project_plan": project_plan,

        # New adaptive plan.
        "revised_project_plan": revised_plan
    }
