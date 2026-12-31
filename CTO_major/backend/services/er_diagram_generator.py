import os
import json 
from google import genai 
from google.genai import types
from dotenv import load_dotenv 
load_dotenv()
def generate_er_diagram(database_schema):
    client=genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")

    )
    prompt = f"""
You are an expert database designer.

Generate a Mermaid ER diagram from this database schema:

{json.dumps(database_schema, indent=2)}

Rules:
1. Use Mermaid erDiagram syntax.
2. Include every table in the schema.
3. Include all columns and their data types.
4. Mark primary keys as PK.
5. Mark foreign keys as FK.
6. Represent relationships using correct cardinalities.
7. Use valid Mermaid entity names without spaces.
8. Do not invent tables or relationships.
9. Return only valid JSON.

Required JSON structure:

{{
    "er_diagram": "Mermaid ER diagram source",
    "entities": ["entity names"],
    "relationships": ["relationship descriptions"]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2
        )
    )

    result = json.loads(response.text)

    if not isinstance(result.get("er_diagram"), str):
        raise ValueError("Invalid ER diagram output")

    if "erDiagram" not in result["er_diagram"]:
        raise ValueError("Generated diagram is not Mermaid ER syntax")

    return result
