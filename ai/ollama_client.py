
import re
import ollama


# Model configuration
MODEL_NAME = "qwen2.5:3b"


def clean_sql_response(response: str) -> str:
    """Remove Markdown formatting from generated SQL."""

    response = response.strip()

    response = re.sub(
        r"^```(?:sql)?\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    response = re.sub(
        r"\s*```$",
        "",
        response
    )

    return response.strip()


def generate_response(prompt: str) -> str:
    """Generate a response using the local Ollama model."""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0,
            "num_ctx": 8192,
            "num_predict": 1024
        }
    )

    content = response["message"]["content"]

    if not content:
        raise ValueError("Ollama returned an empty response.")

    return content.strip()
