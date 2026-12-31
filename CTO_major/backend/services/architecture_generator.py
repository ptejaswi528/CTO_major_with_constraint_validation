
import os
import json
import time

from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

PRIMARY_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODEL = "gemini-3.5-flash"


def is_temporary_error(error):
    message = str(error).upper()

    return any(code in message for code in [
        "503",
        "UNAVAILABLE",
        "429",
        "RESOURCE_EXHAUSTED",
        "500",
        "502",
        "504",
        "INTERNAL",
        "DEADLINE_EXCEEDED"
    ])


def generate_with_retry(client, model, prompt):
    for attempt in range(3):
        try:
            print(
                f"[Architecture Generator] "
                f"{model} - attempt {attempt + 1}/3"
            )

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2
                )
            )

            if not response.text:
                raise ValueError("Empty architecture response from Gemini.")

            return json.loads(response.text)

        except Exception as error:
            if not is_temporary_error(error):
                raise

            if attempt < 2:
                wait_time = 2 ** (attempt + 1)
                print(f"[Architecture Generator] Retrying in {wait_time}s")
                time.sleep(wait_time)
            else:
                raise


def generate_architecture(requirements, tech_rankings):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    client = genai.Client(api_key=api_key)

    project_data = {
        "requirements": requirements,
        "tech_rankings": tech_rankings
    }

    prompt = f"""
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

    try:
        result = generate_with_retry(
            client,
            PRIMARY_MODEL,
            prompt
        )

        print("[Architecture Generator] Primary model succeeded.")
        return result

    except Exception as primary_error:
        if not is_temporary_error(primary_error):
            raise

        print(
            "[Architecture Generator] Primary model unavailable. "
            "Trying fallback model."
        )

        result = generate_with_retry(
            client,
            FALLBACK_MODEL,
            prompt
        )

        print("[Architecture Generator] Fallback model succeeded.")
        return result
