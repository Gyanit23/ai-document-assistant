"""
Chat endpoint: accepts a user message and returns a RAG-grounded answer via Ollama.
"""
import logging
from fastapi import APIRouter, HTTPException, Depends

from models.schemas import ChatRequest, ChatResponse
from services.rag_chain import run_rag
from config import get_settings

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest, settings=Depends(get_settings)):
    """
    Send a message and receive an AI answer grounded in uploaded documents.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        answer, sources = run_rag(
            question=request.message,
            history=request.history,
            persist_dir=settings.chroma_persist_dir,
            embedding_model=settings.ollama_embedding_model,
            chat_model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            top_k=settings.top_k_results,
            document_ids=request.document_ids,
        )
    except Exception as e:
        logger.exception("RAG pipeline error")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

    return ChatResponse(
        answer=answer,
        sources=sources,
        model=settings.ollama_model,
    )
