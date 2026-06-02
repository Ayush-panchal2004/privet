import re
from google import genai
from agent.tools import run_python_code, generate_diagram

class PythonInstructor:
    def __init__(self, client: genai.Client):
        self.client = client

    def generate_code(self, topic: str, level: str) -> str:
        """Writes Python code for the topic."""
        prompt = f"""
        Write a Python script to demonstrate: '{topic}'.
        Target Audience: {level}.
        The code should be educational, well-commented, and runnable.
        Return ONLY the code block wrapped in ```python ... ```.
        """
        response = self.client.models.generate_content(
            model='gemini-1.5-flash-001',
            contents=prompt
        )
        return response.text

class CodeSafetyOfficer:
    def review_and_execute(self, code_block: str) -> str:
        """Reviews code for safety and executes it."""
        # 1. Extract code if wrapped in markdown
        match = re.search(r"```python\s*(.*?)\s*```", code_block, re.DOTALL)
        if match:
            code = match.group(1)
        else:
            code = code_block

        # 2. Safety Checks (Regex)
        forbidden = ["os.system", "subprocess", "shutil.rmtree", "import os", "import subprocess"]
        for term in forbidden:
            if term in code:
                return f"⚠️ Safety Alert: The code contains forbidden term '{term}' and was blocked."

        # 3. Execute
        return run_python_code(code)

class VisualArtist:
    def create_visual(self, description: str) -> str:
        """Generates a diagram."""
        return generate_diagram(description)
