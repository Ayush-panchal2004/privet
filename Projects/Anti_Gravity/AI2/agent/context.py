import json
from google import genai
from google.genai import types
from database import get_user_profile, save_user_profile, get_chat_history

class IntentAnalyzer:
    def __init__(self, client: genai.Client):
        self.client = client

    def analyze(self, user_text: str) -> dict:
        """Determines the user's intent."""
        prompt = f"""
        Analyze the following user input and return a JSON object with:
        - "intent": One of ["chat", "visual_explanation", "code_generation", "research", "quiz", "profile_update"]
        - "topic": The main subject (e.g., "gravity", "python loops").
        - "complexity": "beginner", "intermediate", or "advanced" (infer from text).
        
        User Input: "{user_text}"
        
        Return ONLY the JSON.
        """
        try:
            response = self.client.models.generate_content(
                model='gemini-1.5-flash-001',
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error in IntentAnalyzer: {e}")
            return {"intent": "chat", "topic": "general", "complexity": "beginner"}

class ProfilerAgent:
    def get_profile(self, session_id: str):
        return get_user_profile(session_id)

    def update_profile(self, session_id: str, level: str, style: str, goal: str):
        save_user_profile(session_id, level, style, goal)
        return "Profile updated."

    def is_new_user(self, session_id: str) -> bool:
        return self.get_profile(session_id) is None

class MemoryManager:
    def get_history(self, session_id: str):
        return get_chat_history(session_id)
