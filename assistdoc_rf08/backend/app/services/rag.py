import time
from typing import List, Optional

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import HumanMessage, SystemMessage

from app.core.config import get_settings
from app.models.schemas import AskResponse, Source, Mode
from app.services.ingestion import (
    _get_embeddings,
    _get_vector_store,
    get_document_text,
    list_documents,
)
from app.services.reranker import rerank_chunks   # RF08

settings = get_settings()


def _get_llm():
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
    )


# ── Roteamento automático ─────────────────────────────────
def _decide_mode(document_id: Optional[str], requested_mode: Mode) -> Mode:
    """
    Regra de roteamento:
    - Se usuário forçou um modo, respeita.
    - Se selecionou um doc específico → Long Context
    - Se base tem < 5 documentos → Long Context
    - Caso contrário → RAG
    """
    if requested_mode != Mode.AUTO:
        return requested_mode

    if document_id:
        return Mode.LONG_CONTEXT

    docs = list_documents()
    if len(docs) < 5:
        return Mode.LONG_CONTEXT

    return Mode.RAG


# ── Modo RAG com Re-ranking (RF08) ────────────────────────
def _answer_rag(question: str, history: List[dict]) -> AskResponse:
    start = time.time()

    # 1. Busca semântica — recupera top_k_results chunks (ampliado para o re-ranker)
    vector_store = _get_vector_store()
    results = vector_store.similarity_search_with_score(
        question, k=settings.top_k_results
    )

    if not results:
        return AskResponse(
            answer="Não encontrei informações relevantes nos documentos disponíveis.",
            sources=[],
            mode_used=Mode.RAG,
            latency_ms=round((time.time() - start) * 1000, 2),
        )

    # 2. RF08 — Re-ranking com CrossEncoder
    #    Reordena os chunks por relevância semântica precisa e trunca para
    #    top_k_after_rerank itens antes de montar o prompt.
    results = rerank_chunks(query=question, docs_with_scores=results)

    # 3. Montar contexto com os chunks re-rankeados
    context_parts = []
    sources = []
    for doc, score in results:
        meta = doc.metadata
        filename = meta.get("filename", "desconhecido")
        page = meta.get("page", None)
        context_parts.append(
            f"[Fonte: {filename}, Página {page}]\n{doc.page_content}"
        )
        sources.append(Source(
            filename=filename,
            page=page,
            chunk_preview=doc.page_content[:150],
        ))
    context = "\n\n---\n\n".join(context_parts)

    # 4. Montar histórico de conversa
    messages = [
        SystemMessage(content=(
            "Você é o AssistDoc, um assistente especializado em documentos institucionais. "
            "Responda APENAS com base nos trechos fornecidos abaixo. "
            "Se a informação não estiver nos trechos, responda: "
            "'Não encontrei essa informação nos documentos disponíveis.' "
            "Sempre inclua a fonte no final da resposta no formato: "
            "Fonte: [nome_arquivo], página [X].\n\n"
            f"DOCUMENTOS RECUPERADOS:\n{context}"
        ))
    ]
    for msg in history[-6:]:  # últimas 3 trocas
        role = msg.get("role")
        content = msg.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))

    messages.append(HumanMessage(content=question))

    # 5. Gerar resposta
    llm = _get_llm()
    response = llm.invoke(messages)

    return AskResponse(
        answer=response.content,
        sources=sources,
        mode_used=Mode.RAG,
        latency_ms=round((time.time() - start) * 1000, 2),
    )


# ── Modo Long Context ─────────────────────────────────────
def _answer_long_context(
    question: str,
    history: List[dict],
    document_id: Optional[str] = None,
) -> AskResponse:
    start = time.time()

    if document_id:
        full_text = get_document_text(document_id)
        docs = list_documents()
        doc_info = next((d for d in docs if d["id"] == document_id), None)
        filename = doc_info["filename"] if doc_info else "documento"
        sources = [Source(filename=filename, chunk_preview=full_text[:150])]
    else:
        # Todos os documentos (base pequena)
        all_docs = list_documents()
        texts = []
        sources = []
        for d in all_docs:
            text = get_document_text(d["id"])
            texts.append(f"=== {d['filename']} ===\n{text}")
            sources.append(Source(filename=d["filename"], chunk_preview=text[:150]))
        full_text = "\n\n".join(texts)

    # Truncar se ultrapassar o limite de tokens
    full_text = full_text[: settings.long_context_max_tokens * 4]  # ~4 chars/token

    messages = [
        SystemMessage(content=(
            "Você é o AssistDoc. Analise o documento completo abaixo e responda à pergunta "
            "com base exclusiva no conteúdo fornecido. "
            "Se não encontrar a informação, diga claramente.\n\n"
            f"DOCUMENTO COMPLETO:\n{full_text}"
        ))
    ]
    for msg in history[-6:]:
        if msg.get("role") == "user":
            messages.append(HumanMessage(content=msg["content"]))

    messages.append(HumanMessage(content=question))

    llm = _get_llm()
    response = llm.invoke(messages)

    return AskResponse(
        answer=response.content,
        sources=sources,
        mode_used=Mode.LONG_CONTEXT,
        latency_ms=round((time.time() - start) * 1000, 2),
    )


# ── Ponto de entrada principal ────────────────────────────
def answer_question(
    question: str,
    mode: Mode = Mode.AUTO,
    document_id: Optional[str] = None,
    history: List[dict] = [],
) -> AskResponse:
    final_mode = _decide_mode(document_id, mode)

    if final_mode == Mode.LONG_CONTEXT:
        return _answer_long_context(question, history, document_id)
    else:
        return _answer_rag(question, history)
