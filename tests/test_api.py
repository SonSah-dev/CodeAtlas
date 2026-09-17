from fastapi import FastAPI
from fastapi.testclient import TestClient

from codeatlas.api.routes import create_router


class FailingRAGService:
    def answer(
        self,
        question: str,
        repository_id: str,
        limit: int = 5,
    ) -> str:
        raise RuntimeError(
            "Gemini service is temporarily unavailable. "
            "Please try again later."
        )


def test_ask_returns_503_when_gemini_is_unavailable():
    app = FastAPI()
    app.include_router(create_router(FailingRAGService()))

    client = TestClient(app)

    response = client.post(
        "/ask",
        json={
            "question": "What is authentication?",
            "repository_id": "test-repo",
            "limit": 5,
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Gemini service is temporarily unavailable. "
        "Please try again later."
    )