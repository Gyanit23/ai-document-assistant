"""
Document management endpoints: upload, list, delete.
"""
import json
import logging
import aiofiles
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from models.schemas import (
    DocumentInfo,
    DocumentListResponse,
    DeleteDocumentResponse,
    UploadResponse,
)
from services.document_processor import process_document, validate_file
from services.vector_store import add_documents, delete_document
from config import get_settings

router = APIRouter(prefix="/documents", tags=["documents"])
logger = logging.getLogger(__name__)

REGISTRY_FILE = "document_registry.json"


def _load_registry(upload_dir: str) -> dict:
    path = Path(upload_dir) / REGISTRY_FILE
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_registry(registry: dict, upload_dir: str) -> None:
    path = Path(upload_dir) / REGISTRY_FILE
    with open(path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, default=str)


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    settings=Depends(get_settings),
):
    """Upload and process a document (PDF, DOCX, TXT, MD)."""
    content = await file.read()
    size_bytes = len(content)

    try:
        validate_file(file.filename, size_bytes, settings.max_upload_size_mb)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    import uuid
    document_id = str(uuid.uuid4())
    upload_path = Path(settings.upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)

    safe_name = f"{document_id}_{Path(file.filename).name}"
    file_path = upload_path / safe_name

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    try:
        chunks = process_document(
            file_path=str(file_path),
            document_id=document_id,
            filename=file.filename,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        add_documents(
            chunks=chunks,
            persist_dir=settings.chroma_persist_dir,
            embedding_model=settings.ollama_embedding_model,
            base_url=settings.ollama_base_url,
        )
    except Exception as e:
        file_path.unlink(missing_ok=True)
        logger.exception("Failed to process document '%s'", file.filename)
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

    registry = _load_registry(settings.upload_dir)
    registry[document_id] = {
        "id": document_id,
        "filename": file.filename,
        "size_bytes": size_bytes,
        "chunk_count": len(chunks),
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "status": "ready",
        "file_path": str(file_path),
    }
    _save_registry(registry, settings.upload_dir)

    return UploadResponse(
        document_id=document_id,
        filename=file.filename,
        chunk_count=len(chunks),
        message=f"Document '{file.filename}' processed successfully into {len(chunks)} chunks.",
    )


@router.get("/", response_model=DocumentListResponse)
def list_documents(settings=Depends(get_settings)):
    """List all uploaded documents."""
    registry = _load_registry(settings.upload_dir)
    docs = [DocumentInfo(**v) for v in registry.values()]
    docs.sort(key=lambda d: d.uploaded_at, reverse=True)
    return DocumentListResponse(documents=docs)


@router.delete("/{document_id}", response_model=DeleteDocumentResponse)
def delete_document_endpoint(document_id: str, settings=Depends(get_settings)):
    """Delete a document and all its embeddings."""
    registry = _load_registry(settings.upload_dir)

    if document_id not in registry:
        raise HTTPException(status_code=404, detail="Document not found")

    doc_meta = registry[document_id]

    deleted_chunks = delete_document(
        document_id=document_id,
        persist_dir=settings.chroma_persist_dir,
        embedding_model=settings.ollama_embedding_model,
        base_url=settings.ollama_base_url,
    )

    file_path = Path(doc_meta.get("file_path", ""))
    if file_path.exists():
        file_path.unlink()

    del registry[document_id]
    _save_registry(registry, settings.upload_dir)

    logger.info("Deleted document '%s' (%d chunks removed)", doc_meta["filename"], deleted_chunks)
    return DeleteDocumentResponse(
        message=f"Document '{doc_meta['filename']}' deleted successfully.",
        document_id=document_id,
    )
