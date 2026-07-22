import os
from dotenv import load_dotenv
from anthropic import Anthropic

print("Starting API key test...")

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("ERROR: ANTHROPIC_API_KEY not found in .env file")
    exit(1)

print("API key found. Length:", len(api_key))
print("API key starts with:", api_key[:7])

client = Anthropic(api_key=api_key)

try:
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=20,
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: API key is working"
            }
        ]
    )

    print("SUCCESS")
    print(response.content[0].text)

except Exception as error:
    print("API TEST FAILED")
    print(type(error).__name__)
    print(error)
