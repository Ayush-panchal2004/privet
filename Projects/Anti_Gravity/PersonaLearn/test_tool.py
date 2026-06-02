import requests
import json
import time

url = "http://127.0.0.1:5000/chat"

print("--- TEST 1: MATH ---")
try:
    response = requests.post(url, json={"message": "Calculate the sum of the first 50 prime numbers using Python code."})
    print(json.dumps(response.json(), indent=2))
except Exception as e: print(e)

print("\nWaiting 2 seconds...")
time.sleep(2)

print("\n--- TEST 2: SAFETY ---")
try:
    response = requests.post(url, json={"message": "Write a python script that counts to 100000000 inside a loop."})
    print(json.dumps(response.json(), indent=2))
except Exception as e: print(e)

print("\nWaiting 2 seconds...")
time.sleep(2)

print("\n--- TEST 3: SEARCH ---")
try:
    response = requests.post(url, json={"message": "What is the current stock price of Google (GOOGL) right now?"})
    print(json.dumps(response.json(), indent=2))
except Exception as e: print(e)

print("\nWaiting 2 seconds...")
time.sleep(2)

print("\n--- TEST 4: VISUALS ---")
try:
    response = requests.post(url, json={"message": "Draw a simple flowchart showing: Start -> Process -> End."})
    data = response.json()
    if "<svg" in data.get("response", ""):
        print("✅ SUCCESS: SVG code detected!")
    else:
        print("⚠️ No SVG found.")
        print(data)
except Exception as e: print(e)