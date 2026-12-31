from google import genai
from config import Config
client = genai.Client(api_key=Config.GEMINI_API_KEY)
for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)