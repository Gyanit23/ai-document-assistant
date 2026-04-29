"""
Document processing service: loads, chunks, and prepares documents for embedding.
"""
import os
import uuid
import logging
from pathlib import Path
from typing import Optional

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.schema import Document

logger = logging.getLogger(__name__)


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def get_loader(file_path: str):
    """Return the appropriate LangChain loader based on file extension."""
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return PyPDFLoader(file_path)
    elif ext == ".docx":
        return Docx2txtLoader(file_path)
    elif ext in {".txt", ".md"}:
        return TextLoader(file_path, encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def process_document(
    file_path: str,
    document_id: str,
    filename: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[Document]:
    """
    Load a document from disk, split it into chunks, and attach metadata.

    Returns a list of LangChain Document objects ready for embedding.
    """
    loader = get_loader(file_path)
    raw_docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(raw_docs)

    # Enrich metadata on each chunk
    for idx, chunk in enumerate(chunks):
        chunk.metadata.update(
            {
                "document_id": document_id,
                "filename": filename,
                "chunk_index": idx,
                # page may already be set by PyPDFLoader; keep it if present
                "page": chunk.metadata.get("page", None),
            }
        )

    logger.info(
        "Processed '%s' → %d chunks (chunk_size=%d, overlap=%d)",
        filename,
        len(chunks),
        chunk_size,
        chunk_overlap,
    )
    return chunks


def validate_file(filename: str, size_bytes: int, max_size_mb: int = 50) -> None:
    """Raise ValueError if the file is unsupported or too large."""
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
    max_bytes = max_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise ValueError(
            f"File too large ({size_bytes / 1024 / 1024:.1f} MB). Max allowed: {max_size_mb} MB"
        )
