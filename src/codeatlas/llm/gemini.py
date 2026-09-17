from dotenv import load_dotenv
from google import genai
from google.genai import errors

from codeatlas.llm.provider import LLMProvider


load_dotenv()


class GeminiLLMProvider(LLMProvider):
    def __init__(
        self,
        model: str = "gemini-3.5-flash",
        client=None,
    ):
        self.client = client or genai.Client()
        self.model = model

    def generate(
        self,
        question: str,
        context: str,
    ) -> str:
        prompt = f"""
You are CodeAtlas, an AI assistant that answers questions about a software repository.

Use only the provided repository context to answer the question.

If the context does not contain enough information to answer confidently,
say that the repository context does not provide enough information.

Repository context:

{context}

Question:

{question}
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )
        except errors.ServerError as exc:
            raise RuntimeError(
                "Gemini service is temporarily unavailable. "
                "Please try again later."
            ) from exc

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text