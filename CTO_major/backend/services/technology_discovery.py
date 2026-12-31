import json
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def discover_technologies(requirements, category="backend"):
    prompt = f"""You are a principal software architect advising a real project.

PROJECT CONTEXT:
{json.dumps(requirements, indent=2)}

DECISION AREA: {category}

Identify up to five genuinely suitable {category} technology options for THIS project.
Do not simply list popular tools. Use the functional and non-functional requirements as evidence.
For each candidate:
- Explain which project requirements it supports (cite FR/NFR IDs when available; otherwise quote a short requirement phrase).
- Explain the fit in practical implementation terms.
- Identify concrete trade-offs, operational burden and limitations.
- State the project situations where it is a particularly good fit.
- Mention integration considerations with the likely application stack only when supported by the project context.
- Do not fabricate benchmark numbers, market shares, prices or guaranteed performance.
- Include meaningfully different alternatives, not five near-identical options.
- Do not recommend a technology solely because it is popular.

Return ONLY a JSON array:
[{{
  "technology":"Exact technology/product name",
  "reason":"Project-specific explanation with requirement references",
  "limitations":"Practical drawbacks and risks",
  "strengths":["Concrete strength"],
  "best_fit":"When this option is the right choice",
  "requirement_fit":["FR1", "NFR1"]
}}]
"""
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 0.2},
    )
    result = json.loads(response.text)
    if not isinstance(result, list) or not result:
        raise ValueError("Technology discovery returned no valid candidates.")
    return result
