from google import genai
from agent.tools import web_search

class DeepSearcher:
    def search(self, query: str) -> str:
        """Gathers raw data from the web."""
        return web_search(query)

class SummarizerAgent:
    def __init__(self, client: genai.Client):
        self.client = client

    def summarize(self, query: str, raw_data: str, level: str) -> str:
        """Synthesizes data into a readable summary."""
        prompt = f"""
        You are an expert researcher. Summarize the following search results for a user at the '{level}' academic level.
        Query: {query}
        
        Raw Data:
        {raw_data}
        
        Provide a clear, concise answer with citations if possible.
        """
        response = self.client.models.generate_content(
            model='gemini-1.5-flash-001',
            contents=prompt
        )
        return response.text

class FactChecker:
    def __init__(self, client: genai.Client):
        self.client = client

    def check(self, statement: str) -> str:
        """Verifies a statement."""
        # Simplified for speed: just uses LLM knowledge
        prompt = f"Verify this statement: '{statement}'. Is it factually accurate? Answer Yes/No and briefly explain."
        response = self.client.models.generate_content(
            model='gemini-1.5-flash-001',
            contents=prompt
        )
        return response.text
