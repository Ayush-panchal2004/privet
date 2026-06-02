
import sys
import os
import uuid
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Add project root to path
sys.path.append(os.getcwd())

from agent.core import generate_response
from database import get_user_profile

# Generate a new session ID
session_id = f"test_user_{uuid.uuid4()}"
print(f"Testing with Session ID: {session_id}")

# 1. First Interaction (Should trigger Interviewer Mode)
print("\n--- Interaction 1: Hello ---")
response1 = generate_response("Hello, I want to learn.", session_id)
print(f"Agent: {response1}")

# 2. Provide Details (Should trigger save_profile)
print("\n--- Interaction 2: Providing Details ---")
response2 = generate_response("I am a PhD student. I learn visually. I want to master Quantum Physics.", session_id)
print(f"Agent: {response2}")

# 3. Verify Profile Saved
print("\n--- Verifying Database ---")
profile = get_user_profile(session_id)
if profile:
    print(f"SUCCESS: Profile found: {profile}")
else:
    print("FAILURE: Profile not found.")

# 4. Interaction 3 (Should trigger Tutor Mode)
print("\n--- Interaction 3: Tutor Mode ---")
response3 = generate_response("Explain the concept of superposition.", session_id)
print(f"Agent: {response3}")
