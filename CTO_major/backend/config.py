import os
from dotenv import load_dotenv
from datetime import timedelta
load_dotenv()

class Config:
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    MONGODB_URI = os.getenv("MONGODB_URI")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)