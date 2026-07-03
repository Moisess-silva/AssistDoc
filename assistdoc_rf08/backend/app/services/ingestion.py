import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

from app.core.config import get_settings

settings = get_settings()


def _get_embeddings():
    """Carrega o modelo de embeddings multilingual (roda local)."""
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def _get_vector_store():
    """Retorna o Chroma vector store."""
    return Chroma(
        persist_directory=settings.chroma_path,
        embedding_function=_get_embeddings(),
        collection_name="assistdoc",
    )


def _load_document(filepath: str):
    """Escolhe o loader correto pelo tipo de arquivo."""
    ext = Path(filepath).suffix.lower()
    if ext == ".pdf":
        return PyPDFLoader(filepath).load()
    elif ext == ".docx":
        return Docx2txtLoader(filepath).load()
    elif ext == ".txt":
        return TextLoader(filepath, encoding="utf-8").load()
    else:
        raise ValueError(f"Formato não suportado: {ext}")


def index_document(filepath: str, original_filename: str) -> dict:
    """
    Faz chunking do documento e armazena os embeddings no Chroma.
    Retorna metadados do documento indexado.
    """
    doc_id = str(uuid.uuid4())

    # 1. Carregar documento
    pages = _load_document(filepath)

    # 2. Adicionar metadados em cada página
    for i, page in enumerate(pages):
        page.metadata["doc_id"] = doc_id
        page.metadata["filename"] = original_filename
        page.metadata["uploaded_at"] = datetime.utcnow().isoformat()
        # pypdf já coloca page em metadata; para outros formatos, adicionamos
        if "page" not in page.metadata:
            page.metadata["page"] = i

    # 3. Chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(pages)

    # 4. Armazenar no Chroma
    vector_store = _get_vector_store()
    vector_store.add_documents(chunks)

    return {
        "id": doc_id,
        "filename": original_filename,
        "total_chunks": len(chunks),
        "size_bytes": os.path.getsize(filepath),
        "uploaded_at": datetime.utcnow().isoformat(),
    }


def list_documents() -> List[dict]:
    """Lista todos os documentos únicos indexados."""
    vector_store = _get_vector_store()
    collection = vector_store._collection
    results = collection.get(include=["metadatas"])

    seen = {}
    for meta in results["metadatas"]:
        doc_id = meta.get("doc_id")
        if doc_id and doc_id not in seen:
            seen[doc_id] = {
                "id": doc_id,
                "filename": meta.get("filename", "desconhecido"),
                "total_chunks": 0,
                "size_bytes": meta.get("size_bytes", 0),
                "uploaded_at": meta.get("uploaded_at", ""),
            }
        if doc_id:
            seen[doc_id]["total_chunks"] += 1

    return list(seen.values())


def get_document_text(doc_id: str) -> str:
    """
    Retorna o texto completo de um documento (para modo Long Context).
    """
    vector_store = _get_vector_store()
    collection = vector_store._collection
    results = collection.get(
        where={"doc_id": doc_id},
        include=["documents", "metadatas"],
    )

    # Ordenar por página e reconstruir o texto
    chunks_with_meta = sorted(
        zip(results["documents"], results["metadatas"]),
        key=lambda x: x[1].get("page", 0),
    )
    return "\n\n".join(doc for doc, _ in chunks_with_meta)


def get_total_chunks() -> int:
    """Retorna o total de chunks no vector store."""
    vector_store = _get_vector_store()
    return vector_store._collection.count()
