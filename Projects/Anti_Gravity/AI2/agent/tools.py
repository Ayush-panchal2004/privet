import subprocess
import sys
import os
import requests
import urllib.parse
import random
import uuid
from duckduckgo_search import DDGS

def run_python_code(code: str) -> str:
    """Executes Python code safely."""
    print(f"\n[DEBUG] 🐍 RUNNING CODE...")
    try:
        # Use the current python executable
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=5
        )
        output = result.stdout
        if result.stderr:
            output += f"\nError:\n{result.stderr}"
        return output.strip()
    except subprocess.TimeoutExpired:
        return "Error: Execution timed out."
    except Exception as e:
        return f"Error: {str(e)}"

def generate_diagram(prompt: str) -> str:
    """Generates an image using Google Imagen 3 (with Pollinations.ai fallback)."""
    print(f"\n[DEBUG] 🎨 GENERATING IMAGE: '{prompt}'")
    
    # 1. Setup Paths
    # Ensure static/generated exists
    output_dir = os.path.join(os.getcwd(), "static", "generated")
    os.makedirs(output_dir, exist_ok=True)
    
    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join(output_dir, filename)
    web_path = f"/static/generated/{filename}"

    # 2. Try Google Imagen 3
    try:
        print("[DEBUG] 🚀 Attempting Google Imagen 3...")
        from google import genai
        from google.genai import types
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_images(
                model='imagen-3.0-generate-001',
                prompt=prompt,
                config=types.GenerateImagesConfig(number_of_images=1)
            )
            
            # Save the first image
            if response.generated_images:
                image_bytes = response.generated_images[0].image.image_bytes
                with open(filepath, "wb") as f:
                    f.write(image_bytes)
                print(f"[DEBUG] ✅ Imagen 3 Success! Saved to {filepath}")
                return f"IMAGE_GENERATED: {web_path}"
        else:
            print("[DEBUG] ⚠️ No GOOGLE_API_KEY found.")
            
    except Exception as e:
        print(f"[DEBUG] ⚠️ Imagen 3 Failed: {e}")
        print("[DEBUG] 🔄 Switching to Fallback (Pollinations.ai)...")

    # 3. Fallback: Pollinations.ai
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        seed = random.randint(1, 10000)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?nologo=true&seed={seed}&width=1280&height=720"
        
        response = requests.get(image_url, timeout=30)
        if response.status_code == 200:
            with open(filepath, "wb") as f:
                f.write(response.content)
            print(f"[DEBUG] ✅ Pollinations Success! Saved to {filepath}")
            return f"IMAGE_GENERATED: {web_path}"
        else:
            return f"Error: Pollinations failed with status {response.status_code}"
            
    except Exception as e:
        return f"Error generating image (All methods failed): {str(e)}"

def web_search(query: str) -> str:
    """Searches the web."""
    print(f"\n[DEBUG] 🔍 SEARCHING: '{query}'")
    try:
        results = DDGS().text(query, max_results=3)
        if not results: return "No results."
        return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except Exception as e:
        return f"Error: {str(e)}"
