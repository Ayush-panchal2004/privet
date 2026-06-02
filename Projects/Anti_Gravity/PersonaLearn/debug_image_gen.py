import requests
import urllib.parse
import random
import os

def test_image_gen():
    print("Testing connection to image.pollinations.ai...")
    prompt = "test image"
    encoded_prompt = urllib.parse.quote(prompt)
    seed = random.randint(1, 10000)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?nologo=true&seed={seed}&width=1280&height=720"
    
    print(f"URL: {image_url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(image_url, headers=headers, timeout=30)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Success! Image data received.")
            print(f"Content Type: {response.headers.get('content-type')}")
            print(f"Content Length: {len(response.content)} bytes")
        else:
            print(f"Failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"EXCEPTION: {e}")

if __name__ == "__main__":
    test_image_gen()
