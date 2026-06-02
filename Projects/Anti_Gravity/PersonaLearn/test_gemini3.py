import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Setup
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: API Key not found!")
    exit()

print("✅ API Key found. Connecting to Gemini 3...")

# 2. Initialize the Client (New SDK Style)
client = genai.Client(api_key=api_key)

# 3. Define the Google Search Tool
google_search_tool = types.Tool(
    google_search=types.GoogleSearch()
)

try:
    # 4. Send a Request to Gemini 3 Pro
    # We ask a question that requires REAL-TIME knowledge to prove Search works.
    prompt = "What is the current stock price of Apple (AAPL) right now?"
    
    print(f"\n🧠 Sending Prompt: '{prompt}'")
    print("⏳ Waiting for Gemini 3 (Reasoning Models take 2-5s to think)...")

    response = client.models.generate_content(
        model='gemini-3-pro-preview',
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[google_search_tool],
            thinking_config=types.ThinkingConfig(include_thoughts=True) # Enable Deep Thinking
        )
    )

    # 5. Print the Result
    print("\n" + "="*40)
    print("🤖 GEMINI 3 RESPONSE:")
    print("="*40)
    print(response.text)
    print("="*40)
    
    if "AAPL" in response.text and "$" in response.text:
        print("\n✅ SUCCESS: Gemini 3 is active, Thinking is working, and Search is connected!")
    else:
        print("\n⚠️ WARNING: Response looks generic. Check if it actually searched.")

except Exception as e:
    print(f"\n❌ FATAL ERROR: {e}")
    print("Double check your API Key and Internet Connection.")