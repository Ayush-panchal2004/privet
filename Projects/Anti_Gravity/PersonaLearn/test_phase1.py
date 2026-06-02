
import sys
import os
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Add project root to path
sys.path.append(os.getcwd())

from agent.tools import generate_diagram

print("Testing generate_diagram...")
try:
    result = generate_diagram("A futuristic city with flying cars")
    print(f"Result: {result}")
    
    if "IMAGE_GENERATED:" in result:
        path = result.split(": ")[1].strip()
        # Check if file exists
        # The path is /static/generated/..., we need to check relative to cwd
        local_path = path.lstrip("/")
        if os.path.exists(local_path):
            print(f"SUCCESS: File exists at {local_path}")
        else:
            print(f"FAILURE: File not found at {local_path}")
    else:
        print("FAILURE: Signal string not found.")
        
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
