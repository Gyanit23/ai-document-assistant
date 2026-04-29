"""
Vector store service wrapping ChromaDB via LangChain — using Ollama embeddings.
"""
import logging
from typing import Optional

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain.schema import Document

logger = logging.getLogger(__name__)

# Module-level singleton so the store is initialised once per process
_store: Optional[Chroma] = None
_embeddings: Optional[OllamaEmbeddings] = None


def _get_embeddings(model: str, base_url: str) -> OllamaEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = OllamaEmbeddings(model=model, base_url=base_url)
    return _embeddings


def get_vector_store(persist_dir: str, embedding_model: str, base_url: str) -> Chroma:
    """Return (or create) the singleton Chroma vector store."""
    global _store
    if _store is None:
        embeddings = _get_embeddings(embedding_model, base_url)
        _store = Chroma(
            collection_name="documents",
            embedding_function=embeddings,
            persist_directory=persist_dir,
        )
        logger.info("ChromaDB initialised at '%s'", persist_dir)
    return _store


def add_documents(
    chunks: list[Document],
    persist_dir: str,
    embedding_model: str,
    base_url: str,
) -> None:
    """Embed and store document chunks."""
    store = get_vector_store(persist_dir, embedding_model, base_url)
    store.add_documents(chunks)
    logger.info("Added %d chunks to vector store", len(chunks))


def similarity_search(
    query: str,
    persist_dir: str,
    embedding_model: str,
    base_url: str,
    k: int = 5,
    document_ids: Optional[list[str]] = None,
) -> list[Document]:
    """
    Retrieve the top-k most relevant chunks for a query.
    Optionally filter to specific document IDs.
    """
    store = get_vector_store(persist_dir, embedding_model, base_url)

    where_filter = None
    if document_ids:
        where_filter = {"document_id": {"$in": document_ids}}

    results = store.similarity_search(query, k=k, filter=where_filter)
    return results


def delete_document(
    document_id: str,
    persist_dir: str,
    embedding_model: str,
    base_url: str,
) -> int:
    """Delete all chunks belonging to a document. Returns number of deleted chunks."""
    store = get_vector_store(persist_dir, embedding_model, base_url)
    collection = store._collection

    results = collection.get(where={"document_id": document_id})
    ids_to_delete = results.get("ids", [])

    if ids_to_delete:
        collection.delete(ids=ids_to_delete)
        logger.info(
            "Deleted %d chunks for document_id='%s'", len(ids_to_delete), document_id
        )
    return len(ids_to_delete)
