
import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()


def generate_mermaid_diagrams(architecture):

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    prompt = f"""
You are a software architect and Mermaid diagram expert.

Generate diagrams from this architecture:

{json.dumps(architecture, indent=2)}

Generate exactly three Mermaid diagrams:

1. system_architecture
   - Use graph TD.
   - Show frontend, API/backend, functional modules,
     database and external services when present.

2. component_diagram
   - Use graph TD.
   - Show the major software components and their connections.

3. data_flow_diagram
   - Use flowchart TD.
   - Show how a request moves through the system.

Rules:
- Use valid Mermaid syntax.
- Use simple node IDs without spaces.
- Put descriptive labels inside square brackets.
- Use --> for connections.
- Do not use Markdown code fences.
- Do not invent components absent from the architecture.
- Return ONLY valid JSON.

Required JSON structure:

{{
    "system_architecture": "Mermaid source",
    "component_diagram": "Mermaid source",
    "data_flow_diagram": "Mermaid source"
}}
"""

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0.2
        }
    )

    result = json.loads(response.text)

    required_keys = [
        "system_architecture",
        "component_diagram",
        "data_flow_diagram"
    ]

    for key in required_keys:
        if key not in result or not isinstance(result[key], str):
            raise ValueError(f"Invalid or missing diagram: {key}")

    return result
