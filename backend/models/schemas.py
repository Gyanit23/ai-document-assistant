from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DocumentInfo(BaseModel):
    id: str
    filename: str
    size_bytes: int
    chunk_count: int
    uploaded_at: datetime
    status: str  # "processing" | "ready" | "error"


class DocumentListResponse(BaseModel):
    documents: list[DocumentInfo]


class DeleteDocumentResponse(BaseModel):
    message: str
    document_id: str


class Source(BaseModel):
    document_id: str
    filename: str
    page: Optional[int] = None
    chunk_index: int
    excerpt: str


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    history: list[ChatMessage] = Field(default_factory=list)
    document_ids: Optional[list[str]] = None  # None = search all docs


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    model: str


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    chunk_count: int
    message: str


class ErrorResponse(BaseModel):
    detail: str
