import json
import time

from services.technology_discovery import client
from services.technologyevaluator import load_criteria, calculate_score


def generate_evaluation_with_retry(prompt):
    for attempt in range(3):
        try:
            print(f"[Technology Evaluator] Gemini attempt {attempt + 1}/3")
            return client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.15},
            )
        except Exception as exc:
            message = str(exc).lower()
            temporary = any(token in message for token in ["503", "unavailable", "429", "resource_exhausted", "500", "502", "504"])
            if not temporary or attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))


def evaluate_discovered_technologies(requirements, candidates):
    if not candidates:
        raise ValueError("No technologies to evaluate.")
    criteria = load_criteria()
    criterion_names = [item["name"] for item in criteria]
    expected = {item["technology"] for item in candidates}
    prompt = f"""You are an independent technology evaluation panel.

PROJECT REQUIREMENTS:
{json.dumps(requirements, indent=2)}

DISCOVERED CANDIDATES:
{json.dumps(candidates, indent=2)}

WEIGHTED EVALUATION CRITERIA:
{json.dumps(criteria, indent=2)}

Evaluate every candidate against THIS project's requirements, not generic popularity.
Rate every candidate on every exact criterion from 1 to 5. Higher is better.
For cost, 5 means more affordable. For development_complexity, 5 means easier to build and maintain.
Use the weights exactly as supplied. Ratings are reasoned estimates, not measured benchmarks.
Explain why each score was awarded; refer to actual project needs and candidate limitations.
Do not make unsupported claims about speed, security guarantees, pricing or scale.
Do not change candidate names or omit candidates.

Return ONLY this complete JSON object (populate one entry for every candidate):
{{
  "ratings": {{"exact candidate name": {{"performance":1,"scalability":1,"security":1,"development_complexity":1,"cost":1,"integration":1}}}},
  "explanations": {{"exact candidate name": "Project-specific comparison rationale"}},
  "strengths": {{"exact candidate name": ["specific advantage"]}},
  "tradeoffs": {{"exact candidate name": ["specific limitation or compromise"]}},
  "best_fit": {{"exact candidate name": "Project situations where this option fits best"}},
  "decision_summary": "Compare the leading options and explain the most important trade-off."
}}
"""
    data = json.loads(generate_evaluation_with_retry(prompt).text)
    ratings = data.get("ratings", {})
    if set(ratings) != expected:
        raise ValueError("Returned technologies do not match discovered candidates.")
    for tech, rating in ratings.items():
        if set(rating) != set(criterion_names):
            raise ValueError(f"Criteria do not match for {tech}")
        for criterion, score in rating.items():
            if not isinstance(score, (int, float)) or not 1 <= score <= 5:
                raise ValueError(f"Invalid rating for {tech}: {criterion}")
    rankings = calculate_score(ratings)
    candidate_map = {item["technology"]: item for item in candidates}
    for item in rankings:
        name = item["tech"]
        candidate = candidate_map.get(name, {})
        item.update({
            "explanation": data.get("explanations", {}).get(name) or candidate.get("reason", ""),
            "strengths": data.get("strengths", {}).get(name, candidate.get("strengths", [])),
            "tradeoffs": data.get("tradeoffs", {}).get(name, [candidate.get("limitations", "")] if candidate.get("limitations") else []),
            "best_fit": data.get("best_fit", {}).get(name, candidate.get("best_fit", "")),
            "ratings": ratings[name],
            "requirement_fit": candidate.get("requirement_fit", []),
        })
    return {
        "rankings": rankings,
        "ratings": ratings,
        "explanations": data.get("explanations", {}),
        "decision_summary": data.get("decision_summary", ""),
        "criteria": criteria,
    }
