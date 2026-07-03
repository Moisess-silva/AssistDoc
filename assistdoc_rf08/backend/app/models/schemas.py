from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class Mode(str, Enum):
    RAG = "rag"
    LONG_CONTEXT = "long_context"
    AUTO = "auto"  # sistema decide automaticamente


# ── Request ──────────────────────────────────────────────
class AskRequest(BaseModel):
    question: str
    mode: Mode = Mode.AUTO
    document_id: Optional[str] = None  # para forçar Long Context num doc específico
    conversation_history: List[dict] = []  # histórico de mensagens anteriores


# ── Response ─────────────────────────────────────────────
class Source(BaseModel):
    filename: str
    page: Optional[int] = None
    chunk_preview: str  # primeiros 150 chars do trecho usado


class AskResponse(BaseModel):
    answer: str
    sources: List[Source]
    mode_used: Mode
    latency_ms: float


# ── Documentos ───────────────────────────────────────────
class DocumentInfo(BaseModel):
    id: str
    filename: str
    total_chunks: int
    size_bytes: int
    uploaded_at: str


class DocumentListResponse(BaseModel):
    documents: List[DocumentInfo]
    total: int


# ── Status ───────────────────────────────────────────────
class HealthResponse(BaseModel):
    status: str
    total_documents: int
    total_chunks: int
