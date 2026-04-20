
# app/services/llm.py

from google import genai
from app.core.config import settings

def get_client():
    return genai.Client(api_key=settings.gemini_api_key)

def call_llm(prompt: str) -> str:
    client = get_client()
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )
    return response.text