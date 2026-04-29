"""
FastAPI application entry point.
"""
import logging
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from routers import documents, chat

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Ensure required directories exist
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="AI Document Assistant",
    description="RAG-based chatbot for querying your documents with AI.",
    version="1.0.0",
)

# CORS — allow the React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "model": settings.ollama_model, "embedding": settings.ollama_embedding_model}


@app.get("/debug", tags=["health"])
def debug_check():
    """Test Ollama connectivity and imports."""
    import httpx
    results = {}

    # Check Ollama server
    try:
        r = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
        results["ollama_server"] = "ok"
        results["available_models"] = models
    except Exception as e:
        results["ollama_server"] = f"ERROR: {str(e)}"

    # Check imports
    try:
        from langchain_ollama import ChatOllama, OllamaEmbeddings
        results["langchain_ollama"] = "ok"
    except Exception as e:
        results["langchain_ollama"] = f"ERROR: {str(e)}"

    try:
        from langchain_chroma import Chroma
        results["langchain_chroma"] = "ok"
    except Exception as e:
        results["langchain_chroma"] = f"ERROR: {str(e)}"

    return results


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
