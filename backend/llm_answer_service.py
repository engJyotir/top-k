import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class LLMAnswerService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("❌ OPENAI_API_KEY missing in environment or .env")

        self.client = OpenAI(api_key=api_key)

    def get_relevance_score(self, query: str, review: str) -> float:
        prompt = (
            "You score how relevant a hotel review is to the user's search query.\n"
            f"Query: {query}\n"
            f"Review: {review}\n\n"
            "Return a number from 0.0 to 1.0.\n"
            "Only output the number."
        )

        try:
            resp = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=5,
            )
            val = float(resp.choices[0].message.content.strip())
            return max(0.0, min(1.0, val))
        except:
            return 0.0

    def get_diversity_score(self, review_a: str, review_b: str) -> float:
        prompt = (
            "You score how DIFFERENT two hotel reviews are.\n"
            "1.0 = very different\n"
            "0.0 = very similar\n\n"
            f"Review A:\n{review_a}\n\n"
            f"Review B:\n{review_b}\n\n"
            "Return a number from 0.0 to 1.0.\n"
            "Only output the number."
        )

        try:
            resp = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=5,
            )
            val = float(resp.choices[0].message.content.strip())
            return max(0.0, min(1.0, val))
        except:
            return 0.0
