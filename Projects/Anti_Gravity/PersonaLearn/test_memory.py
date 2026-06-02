import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:5000/chat"

# 1. Generate a unique Session ID for this test run
session_id = str(uuid.uuid4())
print(f"--- STARTING NEW SESSION: {session_id} ---")

# 2. Tell the agent my name (Store Fact)
payload_1 = {
    "session_id": session_id,
    "message": "Hi, my name is Ayush. I am a Physics student."
}

print("\nStep 1: Introducing myself...")
try:
    resp = requests.post(BASE_URL, json=payload_1)
    print("Agent:", resp.json().get("response"))
except Exception as e:
    print("Error:", e)

# 3. Ask for the name back (Retrieve Fact)
payload_2 = {
    "session_id": session_id,
    "message": "Who am I and what do I study?"
}

print("\nStep 2: Testing Memory...")
try:
    resp = requests.post(BASE_URL, json=payload_2)
    print("Agent:", resp.json().get("response"))
except Exception as e:
    print("Error:", e)

print("\n-------------------------------------------------")
print("✅ If the agent knew your name in Step 2, MEMORY IS WORKING.")