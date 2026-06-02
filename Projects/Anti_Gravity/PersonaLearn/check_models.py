
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

print("Attempting to list models...")
try:
    # Try to iterate over the list method if available
    for m in client.models.list():
        print(f"Found model: {m.name}")
except Exception as e:
    print(f"List failed: {e}")

print("\nTesting gemini-1.5-flash-002...")
try:
    response = client.models.generate_content(
        model='gemini-1.5-flash-002',
        contents='Hello'
    )
    print(f"✅ gemini-1.5-flash-002: Success")
except Exception as e:
    print(f"❌ gemini-1.5-flash-002: Failed - {e}")
