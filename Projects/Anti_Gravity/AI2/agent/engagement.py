from google import genai

class GamificationMaster:
    def __init__(self, client: genai.Client):
        self.client = client

    def create_quiz(self, topic: str, level: str) -> str:
        """Generates a 3-question quiz."""
        prompt = f"""
        Create a short 3-question quiz about '{topic}' for a '{level}' student.
        Format:
        1. Question
        - A) Option
        - B) Option
        - C) Option
        (Correct Answer: X)
        
        ...
        """
        response = self.client.models.generate_content(
            model='gemini-1.5-flash-001',
            contents=prompt
        )
        return response.text
