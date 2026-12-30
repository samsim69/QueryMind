
from ai.gemini_client import generate_response

prompt = "Explain what SQL is in two simple sentences."

response = generate_response(prompt)

print("\nGemini Response:")
print(response)
