import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Locate the project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Retrieve Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")


# Initialise Gemini client
client = genai.Client(api_key=API_KEY)

# Model configuration
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_response(prompt: str) -> str:
    """Generate a response using Gemini."""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text.strip()