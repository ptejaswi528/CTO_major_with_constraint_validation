import os 
import json 
from google import genai 
from google.genai import types
from dotenv import load_dotenv
load_dotenv()
def generate_architecture(requirements,tech_rankings):
    client=genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")

    )
    project_data={
        "requirements":requirements,
        "tech_rankings":tech_rankings
    }
    prompt=f"""
    You are a senior software architect.

    Analyze this project information:

    {json.dumps(project_data, indent=2)}

    Generate a detailed software architecture description.

    Consider:
    1. Project requirements
    2. Recommended technologies
    3. Functional modules
    4. Non-functional requirements
    5. Scalability
    6. Security
    7. Maintainability

    Return ONLY valid JSON with these fields:

    {{
        "architecture_name": "string",
        "architecture_style": "string",
        "description": "string",
        "technology_stack": ["string"],
        "components": [
            {{
                "name": "string",
                "responsibility": "string"
            }}
        ],
        "data_flow": ["string"],
        "security_considerations": ["string"],
        "scalability_strategy": "string",
        "deployment_overview": "string"
    }}
    """
    response=client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2

        )
    )
    return json.loads(response.text)


















































