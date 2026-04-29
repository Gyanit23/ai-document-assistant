"""
RAG chain using Ollama (local LLM) — no API key needed.
"""
import logging
from typing import Optional

from langchain_ollama import ChatOllama
from langchain.schema import Document, HumanMessage, AIMessage, SystemMessage

from services.vector_store import similarity_search
from models.schemas import ChatMessage, Source

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful AI document assistant. Your job is to answer questions \
based strictly on the provided document context.

Guidelines:
- Answer only from the provided context. Do not make up information.
- If the context does not contain enough information to answer, say so clearly.
- Be concise but thorough. Use bullet points or numbered lists when appropriate.
- When referencing specific information, mention the source document name.
- If asked about something outside the documents, politely redirect to the available content."""


def _build_context_block(docs: list[Document]) -> str:
    """Format retrieved chunks into a readable context block."""
    if not docs:
        return "No relevant document context found."

    parts = []
    for i, doc in enumerate(docs, 1):
        filename = doc.metadata.get("filename", "Unknown")
        page = doc.metadata.get("page")
        page_str = f", page {page + 1}" if page is not None else ""
        parts.append(
            f"[Source {i}: {filename}{page_str}]\n{doc.page_content.strip()}"
        )
    return "\n\n---\n\n".join(parts)


def _docs_to_sources(docs: list[Document]) -> list[Source]:
    """Convert LangChain Documents to Source schema objects."""
    sources = []
    seen = set()
    for doc in docs:
        meta = doc.metadata
        doc_id = meta.get("document_id", "")
        chunk_idx = meta.get("chunk_index", 0)
        key = (doc_id, chunk_idx)
        if key in seen:
            continue
        seen.add(key)
        sources.append(
            Source(
                document_id=doc_id,
                filename=meta.get("filename", "Unknown"),
                page=meta.get("page"),
                chunk_index=chunk_idx,
                excerpt=doc.page_content[:200].strip()
                + ("…" if len(doc.page_content) > 200 else ""),
            )
        )
    return sources


def run_rag(
    question: str,
    history: list[ChatMessage],
    persist_dir: str,
    embedding_model: str,
    chat_model: str,
    base_url: str,
    top_k: int = 5,
    document_ids: Optional[list[str]] = None,
) -> tuple[str, list[Source]]:
    """
    Full RAG pipeline:
    1. Retrieve relevant chunks from the vector store.
    2. Build a prompt with context + conversation history.
    3. Call Ollama LLM and return the answer + sources.
    """
    # Step 1: Retrieve
    retrieved_docs = similarity_search(
        query=question,
        persist_dir=persist_dir,
        embedding_model=embedding_model,
        base_url=base_url,
        k=top_k,
        document_ids=document_ids,
    )

    # Step 2: Build messages
    context_block = _build_context_block(retrieved_docs)

    messages = [
        SystemMessage(
            content=f"{SYSTEM_PROMPT}\n\n"
            f"=== DOCUMENT CONTEXT ===\n{context_block}\n=== END CONTEXT ==="
        )
    ]

    # Append conversation history (last 10 turns)
    for msg in history[-10:]:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            messages.append(AIMessage(content=msg.content))

    messages.append(HumanMessage(content=question))

    # Step 3: Generate with Ollama
    llm = ChatOllama(model=chat_model, base_url=base_url, temperature=0.2)
    response = llm.invoke(messages)
    answer = response.content

    sources = _docs_to_sources(retrieved_docs)
    logger.info("RAG answer generated. Sources: %d, Model: %s", len(sources), chat_model)
    return answer, sources
