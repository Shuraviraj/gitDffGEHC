import ollama
from .config import OLLAMA_BASE_URL, OLLAMA_MODEL

class AIClient:
    def __init__(self):
        self.client = ollama.Client(host=OLLAMA_BASE_URL)
        self.model = OLLAMA_MODEL

    def review_diff(self, diff_text):
        prompt = f"""
        You are a senior software engineer code reviewer. 
        Review the following git diffs and provide constructive feedback.
        Focus on:
        1. Potential bugs
        2. Code style and best practices
        3. Security vulnerabilities
        4. Performance improvements

        Diff:
        {diff_text}
        
        Provide the review in markdown format.
        """
        
        try:
            response = self.client.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt},
            ])
            return response['message']['content']
        except Exception as e:
            return f"Error generating review: {e}"

if __name__ == "__main__":
    client = AIClient()
    # print(client.review_diff("test diff"))
