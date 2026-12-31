
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )

# Initialize Gemini
client = genai.Client(api_key=api_key)

# Test API connection
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain Artificial Intelligence in 3 simple sentences."
)

print("\nGemini API Connection Successful!\n")
print(response.text)
