from fastapi import APIRouter, HTTPException

from codeatlas.api.models import AskRequest, AskResponse
from codeatlas.rag import RAGService


def create_router(rag_service: RAGService) -> APIRouter:
    router = APIRouter()

    @router.post("/ask", response_model=AskResponse)
    def ask(request: AskRequest) -> AskResponse:
        try:
            answer = rag_service.answer(
                question=request.question,
                repository_id=request.repository_id,
                limit=request.limit,
            )
        except RuntimeError as exc:
            raise HTTPException(
                status_code=503,
                detail=str(exc),
            ) from exc

        return AskResponse(answer=answer)

    return router