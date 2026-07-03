"""
RF08 — Re-ranking com CrossEncoder (Bônus +10 pts)

Refina os chunks recuperados pelo ChromaDB antes de enviá-los ao LLM.
Usa o modelo CrossEncoder ms-marco-MiniLM-L-6-v2 (gratuito, local, CPU).

Fluxo:
    ChromaDB retorna TOP-K chunks (busca vetorial por similaridade cosseno)
    → CrossEncoder puntua cada par (pergunta, chunk) com atenção cruzada
    → chunks reordenados pelo score CrossEncoder
    → apenas os TOP-N finais seguem para o prompt do LLM

Por que CrossEncoder é mais preciso que busca vetorial?
    - Embeddings (bi-encoder): pergunta e chunk são codificados separadamente
      → rápido, mas perde interações entre tokens de ambos.
    - CrossEncoder: processa (pergunta + chunk) juntos → atenção cruzada
      captura interações finas → score de relevância mais preciso.
    - Desvantagem: mais lento → por isso usamos apenas para re-rankear
      um conjunto pequeno já pré-filtrado (top_k_results = 10).
"""

import logging
from functools import lru_cache
from typing import List, Tuple

from langchain.schema import Document
from sentence_transformers import CrossEncoder

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


@lru_cache(maxsize=1)
def _get_cross_encoder() -> CrossEncoder:
    """
    Carrega o CrossEncoder uma única vez e mantém em cache.
    O modelo (~80 MB) é baixado automaticamente pelo sentence-transformers
    no primeiro uso e cacheado em ~/.cache/huggingface.
    """
    logger.info(f"Carregando CrossEncoder: {settings.reranker_model}")
    model = CrossEncoder(
        settings.reranker_model,
        max_length=settings.reranker_max_length,
    )
    logger.info("CrossEncoder carregado com sucesso.")
    return model


def rerank_chunks(
    query: str,
    docs_with_scores: List[Tuple[Document, float]],
) -> List[Tuple[Document, float]]:
    """
    Recebe os chunks pré-filtrados pelo ChromaDB e aplica re-ranking
    com CrossEncoder para refinar a ordenação por relevância.

    Args:
        query: pergunta do usuário
        docs_with_scores: lista de (Document, similarity_score) do ChromaDB

    Returns:
        Lista re-ordenada por score CrossEncoder (maior = mais relevante),
        truncada para top_k_after_rerank itens.
    """
    if not docs_with_scores:
        return []

    # Se desabilitado na config, retorna sem reordenar
    if not settings.reranker_enabled:
        logger.debug("Re-ranking desabilitado — retornando ordem original.")
        return docs_with_scores[: settings.top_k_after_rerank]

    cross_encoder = _get_cross_encoder()

    # Prepara pares (query, chunk_text) para o CrossEncoder
    pairs = [(query, doc.page_content) for doc, _ in docs_with_scores]

    # Pontua todos os pares em batch (eficiente na CPU)
    cross_scores = cross_encoder.predict(pairs, show_progress_bar=False)

    # Combina chunk + score CrossEncoder e ordena do maior para o menor
    reranked = sorted(
        zip(docs_with_scores, cross_scores),
        key=lambda x: x[1],
        reverse=True,
    )

    # Extrai apenas os (Document, similarity_score) originais, reordenados
    # Mantém o similarity_score original para exibição; o CrossEncoder score
    # é usado apenas para ordenação interna.
    result = [item for (item, _ce_score) in reranked]

    # Trunca para o número final desejado de chunks
    result = result[: settings.top_k_after_rerank]

    logger.info(
        f"Re-ranking: {len(docs_with_scores)} chunks → "
        f"top {len(result)} selecionados pelo CrossEncoder."
    )

    return result
