import google.generativeai as genai
from config import GEMINI_API_KEY


class GeminiClient:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("Missing GEMINI_API_KEY")

        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    def summarize(self, text: str) -> str:
        prompt = f"""
        Summarize the following note clearly and concisely:

        {text}
        """
        response = self.model.generate_content(prompt)
        return response.text.strip()

    def extract_tasks(self, text: str) -> str:
        prompt = f"""
        Extract actionable tasks from this note.
        Return as bullet points:

        {text}
        """
        response = self.model.generate_content(prompt)
        return response.text.strip()
    
    def extract_tasks(self, text: str) -> str:
            prompt = f"""
        Extract actionable tasks from this note.
        Return short bullet points only.

        NOTE:
        {text}
        """
            response = self.model.generate_content(prompt)
            return response.text.strip()


    def rewrite_clean(self, text: str) -> str:
            prompt = f"""
        Rewrite this note clearly and professionally.
        Keep the meaning, but make it cleaner and easier to read.

        NOTE:
        {text}
        """
            response = self.model.generate_content(prompt)
            return response.text.strip()