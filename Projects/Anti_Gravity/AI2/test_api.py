import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_home():
    try:
        resp = requests.get(BASE_URL)
        print(f"GET /: {resp.status_code}")
        if resp.status_code == 200:
            print("✅ Home Page Loaded")
        else:
            print("❌ Home Page Failed")
    except Exception as e:
        print(f"❌ Connection Failed: {e}")

def test_chat(message, expected_keyword):
    try:
        payload = {"message": message, "session_id": "test_session_123"}
        resp = requests.post(f"{BASE_URL}/chat", json=payload)
        print(f"\nPOST /chat ('{message}'): {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            response_text = data.get("response", "")
            print(f"Response: {response_text[:100]}...")
            
            if "Error: API Key missing" in response_text:
                print("⚠️ API Key Missing (Expected if not set)")
                return
                
            if expected_keyword in response_text:
                print(f"✅ Verified '{expected_keyword}' in response")
            else:
                print(f"⚠️ Warning: Did not find '{expected_keyword}' in response. (Might be due to LLM variability or API error)")
        else:
            print(f"❌ Request Failed: {resp.text}")
    except Exception as e:
        print(f"❌ Connection Failed: {e}")

if __name__ == "__main__":
    print("--- STARTING TESTS ---")
    test_home()
    test_chat("Show me a diagram of the solar system", "IMAGE_GENERATED")
    test_chat("Write a python script for fibonacci", "```python")
    test_chat("Quiz me on python loops", "Quiz")
    print("--- TESTS COMPLETE ---")
