import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


def validate_project_requirements(requirements):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    prompt = f"""You are an independent senior CTO reviewing an extracted SRS requirements catalogue.

REQUIREMENTS:
{json.dumps(requirements, indent=2)}

Perform a rigorous, evidence-based review. Assess clarity, completeness, consistency,
feasibility, testability, security, performance, scalability and maintainability.

Important distinctions:
- A missing requirement is a gap, not proof that the system is insecure or defective.
- Never claim the SRS contains something that is not in the supplied catalogue.
- Distinguish confirmed issues from questions and recommended additions.
- Tie every finding to affected requirement IDs when possible.
- Explain the practical consequence, not just a generic label.
- Recommendations must be specific and actionable for this project.
- Do not invent business rules, users, integrations, regulations or performance targets.
- For vague requirements, suggest what needs to be specified without inventing its answer.
- Quality score is a reasoned completeness/readability indicator, not a certified metric.
- Keep findings concise but meaningful; avoid generic boilerplate.

Return ONLY valid JSON:
{{
  "validation_status":"valid|needs_improvement|incomplete",
  "overall_assessment":"2-4 sentence CTO assessment specific to this project",
  "quality_score":0,
  "score_explanation":"Why this score was assigned",
  "strengths":["Specific strength found in the submitted requirements"],
  "findings":[{{
    "category":"clarity|completeness|consistency|feasibility|security|performance|scalability|testability",
    "severity":"critical|high|medium|low",
    "description":"What is unclear, missing or conflicting and why it matters",
    "affected_requirement_ids":["FR1"],
    "recommendation":"Concrete action to improve it"
  }}],
  "missing_requirements":[{{"description":"Potential requirement area to define", "reason":"Why it matters to this project", "priority":"high|medium|low"}}],
  "suggested_requirements":[{{"id":"SUG1", "description":"Proposed requirement clearly marked as a suggestion", "reason":"Project-specific justification"}}],
  "clarification_questions":["Question the project owner should answer"],
  "next_steps":["Prioritized action to improve the SRS"]
}}
"""
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.15),
    )
    result = json.loads(response.text)
    if result.get("validation_status") not in ["valid", "needs_improvement", "incomplete"]:
        raise ValueError("Invalid validation status")
    if not isinstance(result.get("findings"), list):
        raise ValueError("Invalid findings")
    result.setdefault("strengths", [])
    result.setdefault("missing_requirements", [])
    result.setdefault("suggested_requirements", [])
    result.setdefault("clarification_questions", [])
    result.setdefault("next_steps", [])
    return result
