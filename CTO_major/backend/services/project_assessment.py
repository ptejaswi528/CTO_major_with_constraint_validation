"""Evidence-based feasibility, risk and cost assessment for SRS projects.

All financial figures are planning estimates, not vendor quotations. The report
includes the assumptions used so users can replace them with local rates.
"""

import re


def _items(requirements):
    requirements = requirements or {}
    return (requirements.get("functional_requirements") or []) + (requirements.get("non_functional_requirements") or [])


def _text(value):
    return str(value or "").lower()


def _money(value, currency):
    symbol = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}.get(currency, f"{currency} ")
    return f"{symbol}{value:,.0f}"


def generate_project_assessment(requirements, technology_rankings, architecture,
                                project_plan, constraints=None, developers=None):
    constraints = constraints or {}
    developers = developers or []
    items = _items(requirements)
    fr = requirements.get("functional_requirements") or []
    nfr = requirements.get("non_functional_requirements") or []
    project_name = requirements.get("project_name", "Software project")
    all_text = " ".join(_text(x.get("description")) for x in items if isinstance(x, dict))
    all_text += " " + _text(architecture)

    # Feasibility: transparent weighted indicators rather than an unexplained LLM score.
    total = len(items)
    requirement_score = min(100, 45 + total * 1.1) if total else 20
    rankings = technology_rankings.get("rankings", []) if isinstance(technology_rankings, dict) else []
    scores = [float(x.get("score", 0)) for x in rankings if isinstance(x, dict) and str(x.get("score", "")).replace(".", "", 1).isdigit()]
    technology_score = min(100, max(35, sum(scores) / len(scores))) if scores else 55
    architecture_score = 85 if architecture else 35
    tasks = project_plan.get("project_tasks", []) if isinstance(project_plan, dict) else []
    task_score = 85 if len(tasks) >= max(5, total * 0.35) else (65 if tasks else 35)
    estimated_days = sum(max(1, int(t.get("estimated_duration_days", 1))) for t in tasks)
    deadline_days = constraints.get("deadline_days")
    timeline_score = 85
    if deadline_days:
        try:
            deadline_days = int(deadline_days)
            # Aggregate task days are effort-days; use an optimistic parallelism adjustment.
            projected_calendar_days = max(1, round(estimated_days / max(1, len(developers) or int(constraints.get("team_size") or 2)) * 1.35))
            timeline_score = 95 if projected_calendar_days <= deadline_days else max(20, round(95 * deadline_days / projected_calendar_days))
        except (TypeError, ValueError):
            deadline_days = None
    feasibility_score = round(requirement_score * .20 + technology_score * .25 + architecture_score * .20 + task_score * .20 + timeline_score * .15)
    verdict = "High feasibility" if feasibility_score >= 80 else "Moderate feasibility" if feasibility_score >= 60 else "Low feasibility"
    feasibility_findings = [
        {"factor": "Requirement scope", "score": round(requirement_score), "finding": f"{len(fr)} functional and {len(nfr)} non-functional requirements were identified."},
        {"factor": "Technology suitability", "score": round(technology_score), "finding": "Based on the available technology ranking scores." if scores else "Technology ranking scores were unavailable; a conservative default was used."},
        {"factor": "Architecture readiness", "score": round(architecture_score), "finding": "An architecture recommendation is available." if architecture else "Architecture details are incomplete."},
        {"factor": "Delivery planning", "score": round(task_score), "finding": f"{len(tasks)} implementation tasks were generated."},
        {"factor": "Timeline", "score": round(timeline_score), "finding": "Deadline was not supplied." if not deadline_days else f"Deadline constraint: {deadline_days} days."},
    ]
    recommendations = []
    if not nfr:
        recommendations.append("Define measurable non-functional requirements for performance, availability, security and scalability.")
    if len(fr) > 30:
        recommendations.append("Deliver the project in prioritized releases; validate the highest-value requirements first.")
    if deadline_days and timeline_score < 70:
        recommendations.append("Revisit the deadline, reduce the first-release scope or add appropriately skilled developers.")
    if not developers:
        recommendations.append("Confirm developer availability and skill coverage before treating the delivery schedule as committed.")
    if not recommendations:
        recommendations.append("Validate estimates with the delivery team and confirm acceptance criteria before implementation.")

    # Cost range uses task effort and disclosed editable rate assumptions.
    currency = str(constraints.get("currency") or "INR").upper()
    if currency not in {"INR", "USD", "EUR", "GBP"}:
        currency = "INR"
    if currency == "INR":
        low_rate, high_rate = 600, 1200
        infra_month_low, infra_month_high = 3000, 15000
        api_month_low, api_month_high = 1000, 10000
    elif currency == "USD":
        low_rate, high_rate = 30, 75
        infra_month_low, infra_month_high = 50, 300
        api_month_low, api_month_high = 20, 200
    elif currency == "EUR":
        low_rate, high_rate = 28, 70
        infra_month_low, infra_month_high = 45, 280
        api_month_low, api_month_high = 18, 180
    else:
        low_rate, high_rate = 25, 60
        infra_month_low, infra_month_high = 40, 250
        api_month_low, api_month_high = 15, 160
    hours_per_task_day = 6
    effort_hours = estimated_days * hours_per_task_day
    development_low = effort_hours * low_rate
    development_high = effort_hours * high_rate
    infra_months = 12
    infra_low, infra_high = infra_month_low * infra_months, infra_month_high * infra_months
    api_used = bool(re.search(r"\b(api|llm|gemini|openai|payment|maps|sms|email service)\b", all_text))
    api_low = api_month_low * infra_months if api_used else 0
    api_high = api_month_high * infra_months if api_used else 0
    contingency_low = (development_low + infra_low + api_low) * .10
    contingency_high = (development_high + infra_high + api_high) * .20
    total_low = round(development_low + infra_low + api_low + contingency_low)
    total_high = round(development_high + infra_high + api_high + contingency_high)
    maintenance_low = round(development_low * .15 + (infra_month_low + (api_month_low if api_used else 0)) * 12)
    maintenance_high = round(development_high * .25 + (infra_month_high + (api_month_high if api_used else 0)) * 12)
    budget = constraints.get("budget")
    budget_comparison = {"provided": False, "status": "not_provided", "message": "Add a budget to compare the estimate against your spending limit."}
    try:
        if budget not in (None, ""):
            budget_value = float(budget)
            budget_comparison = {
                "provided": True,
                "budget": budget_value,
                "status": "within_budget" if total_high <= budget_value else "at_risk" if total_low <= budget_value else "over_budget",
                "message": "The high estimate is within the stated budget." if total_high <= budget_value else "The estimate range overlaps the budget; validate scope and supplier rates." if total_low <= budget_value else "Even the low estimate exceeds the stated budget; reduce scope or increase the budget."
            }
    except (TypeError, ValueError):
        pass
    cost_estimate = {
        "currency": currency,
        "estimated_total": {"low": total_low, "high": total_high, "formatted": f"{_money(total_low, currency)} – {_money(total_high, currency)}"},
        "development": {"low": round(development_low), "high": round(development_high), "effort_hours": effort_hours},
        "infrastructure_12_months": {"low": round(infra_low), "high": round(infra_high)},
        "third_party_services_12_months": {"low": round(api_low), "high": round(api_high), "included": api_used},
        "contingency": {"low": round(contingency_low), "high": round(contingency_high)},
        "annual_maintenance_after_launch": {"low": maintenance_low, "high": maintenance_high},
        "budget_comparison": budget_comparison,
        "assumptions": [
            f"Task effort is estimated at {estimated_days} person-days, with {hours_per_task_day} productive hours per day.",
            f"Blended developer rate assumption: {_money(low_rate, currency)}–{_money(high_rate, currency)} per hour; replace with actual team rates.",
            "Infrastructure and third-party service amounts are broad 12-month planning allowances, not provider quotations.",
            "A 10–20% contingency is included. Taxes, hardware, licensing and one-time procurement may need separate estimates."
        ]
    }

    # Risk register is based on explicit requirement and architecture signals.
    risks = []
    def add_risk(category, title, trigger, likelihood, impact, mitigation):
        risks.append({"category": category, "risk": title, "trigger": trigger, "likelihood": likelihood, "impact": impact, "severity": "High" if likelihood == "High" and impact == "High" else "Medium" if "High" in (likelihood, impact) else "Low", "mitigation": mitigation})
    if not nfr:
        add_risk("Requirements", "Quality expectations are underspecified", "No non-functional requirements were identified.", "High", "High", "Agree measurable security, performance, availability and scalability targets before architecture sign-off.")
    if len(fr) >= 25:
        add_risk("Schedule", "Large feature scope may cause schedule slippage", f"{len(fr)} functional requirements were identified.", "High", "High", "Prioritize an MVP, sequence releases and review progress against milestone exit criteria.")
    if re.search(r"\b(ai|machine learning|llm|recommendation|prediction|generative)\b", all_text):
        add_risk("Technical", "AI output quality and operating cost may vary", "Requirements or architecture indicate AI/ML functionality.", "Medium", "High", "Create evaluation datasets, human review paths, usage limits, fallback behavior and ongoing quality monitoring.")
    if re.search(r"\b(payment|financial|card|bank|personal data|medical|patient|sensitive)\b", all_text):
        add_risk("Security and privacy", "Sensitive information may be exposed or mishandled", "Sensitive or financial data appears in requirements.", "Medium", "High", "Apply least-privilege access, encryption, secure secrets handling, audit logs and applicable compliance review.")
    if re.search(r"\b(real.?time|1000|concurrent|high availability|millisecond|low latency)\b", all_text):
        add_risk("Performance", "Load or latency targets may not be met", "Real-time, concurrency or strict response-time language was detected.", "Medium", "High", "Define workload profiles and run load, stress and capacity tests before launch.")
    if re.search(r"\b(third.?party|external api|payment gateway|maps|sms|email provider)\b", all_text):
        add_risk("Integration", "External service dependency may interrupt workflows", "Third-party integration language was detected.", "Medium", "Medium", "Use timeouts, retries with backoff, idempotency, monitoring and documented fallback paths.")
    if deadline_days and timeline_score < 75:
        add_risk("Schedule", "Requested deadline may be difficult to meet", f"Estimated timeline score is {timeline_score}/100 against {deadline_days} days.", "High", "High", "Reduce first-release scope, confirm team capacity and re-estimate after task decomposition.")
    if not developers:
        add_risk("Resources", "Delivery capacity has not been confirmed", "No developer profiles were supplied to the workflow.", "Medium", "Medium", "Add developer profiles and validate skills, availability and ownership before committing dates.")
    if not risks:
        add_risk("Delivery", "Implementation assumptions may change", "The current assessment is based on the supplied SRS and generated design.", "Low", "Medium", "Review risks at each milestone and update estimates when requirements or architecture change.")

    high_risks = sum(1 for r in risks if r["severity"] == "High")
    return {
        "feasibility": {"score": feasibility_score, "verdict": verdict, "factors": feasibility_findings, "recommendations": recommendations, "estimated_effort_person_days": estimated_days},
        "risk_assessment": {"overall_level": "High" if high_risks >= 2 else "Medium" if high_risks else "Low", "risk_count": len(risks), "risks": risks},
        "cost_estimation": cost_estimate,
        "assessment_note": "AI-assisted planning estimates based on the submitted requirements and generated project plan. Validate with stakeholders and actual vendor/team rates before committing budget or delivery dates."
    }
