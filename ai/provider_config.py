import os
from pathlib import Path

from dotenv import load_dotenv


# Locate the project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Select the AI provider
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").strip().lower()

# Supported providers
SUPPORTED_PROVIDERS = ["gemini", "ollama"]

if AI_PROVIDER not in SUPPORTED_PROVIDERS:
    raise ValueError(
        f"Unsupported AI provider: {AI_PROVIDER}. "
        f"Choose one of: {', '.join(SUPPORTED_PROVIDERS)}"
    )