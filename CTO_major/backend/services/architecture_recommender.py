import os 
import json 
from google import genai 
from google.genai import types
from dotenv import load_dotenv
load_dotenv()
def recommend_architecture(requirements,technology_rankings,team_size=None,budget=None):
    client=genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )
    project_data={
        "requirements":requirements,
        "technology_rankings":technology_rankings,
        "team_size":team_size,
        "budget":budget
    }
    prompt = f"""
    You are a software architecture expert working as
    a Virtual CTO.

    Analyze the following project information:

    {json.dumps(project_data, indent=2)}

    Recommend the most suitable software architecture.

    Consider:
    - Functional requirements
    - Non-functional requirements
    - Project complexity
    - Scalability
    - Maintainability
    - Team size
    - Budget
    - Technology compatibility

    Consider architectures such as:
    - Modular Monolith
    - Layered Architecture
    - Microservices
    - Event-Driven Architecture
    - Clean Architecture

    Do not assume microservices are always better.
    Do not invent missing project constraints.
    State any assumptions clearly.

    Return a JSON object with these fields:

    recommended_architecture: string
    reason: string
    components: list of strings
    advantages: list of strings
    tradeoffs: list of strings
    scaling_strategy: string
    deployment_strategy: string
    assumptions: list of strings
    """
    response=client.models.generate_content(
       model="gemini-3.1-flash-lite",
       contents=prompt,
       config=types.GenerateContentConfig(
          response_mime_type="application/json",
          temperature=0.2
       )
    )
    result=json.loads(response.text)
    return result
