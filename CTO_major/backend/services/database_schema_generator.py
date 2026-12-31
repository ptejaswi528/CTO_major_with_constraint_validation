
import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


def generate_database_schema(requirements, architecture):

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    project_data = {
        "requirements": requirements,
        "architecture": architecture
    }

    prompt = f"""
You are an expert database architect.

Analyze the following project requirements and architecture:

{json.dumps(project_data, indent=2)}

Design a suitable relational database schema.

Consider:
1. Functional requirements
2. Data entities
3. Relationships between entities
4. Primary and foreign keys
5. Appropriate SQL data types
6. Data integrity constraints
7. Normalization
8. Indexing for performance

Rules:
- Identify entities from the actual requirements.
- Do not assume unnecessary tables.
- Use appropriate SQL data types.
- Every table must have a primary key.
- Define foreign keys where relationships exist.
- Avoid duplicate attributes.
- Clearly identify assumptions.
- Use the database technology from the architecture.
- Do not invent business requirements.

Return ONLY valid JSON with this structure:

{{
    "database_name": "string",
    "database_type": "string",
    "tables": [
        {{
            "table_name": "string",
            "description": "string",
            "columns": [
                {{
                    "column_name": "string",
                    "data_type": "string",
                    "primary_key": false,
                    "foreign_key": null,
                    "nullable": false,
                    "unique": false
                }}
            ],
            "indexes": ["string"]
        }}
    ],
    "relationships": [
        {{
            "from_table": "string",
            "to_table": "string",
            "relationship_type": "string",
            "description": "string"
        }}
    ],
    "design_decisions": ["string"],
    "assumptions": ["string"]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
            max_output_tokens=4096
        )
    )

    result = json.loads(response.text)

    if not isinstance(result.get("tables"), list):
        raise ValueError("Invalid database schema: tables must be a list")

    for table in result["tables"]:
        if not table.get("table_name") or not isinstance(
            table.get("columns"), list
        ):
            raise ValueError("Invalid table definition")

    return result
