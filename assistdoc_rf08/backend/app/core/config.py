from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "AssistDoc"
    debug: bool = False

    # Groq / LLM
    groq_api_key: str
    llm_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.1
    llm_max_tokens: int = 1024

    # Embeddings
    embedding_model: str = "intfloat/multilingual-e5-large"

    # Chroma
    chroma_path: str = "./data/chroma_db"

    # RAG — busca vetorial inicial (busca mais ampla para o re-ranker filtrar)
    chunk_size: int = 500
    chunk_overlap: int = 80
    top_k_results: int = 10          # aumentado: recupera mais para o re-ranker escolher

    # RF08 — Re-ranking com CrossEncoder
    reranker_enabled: bool = True
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    reranker_max_length: int = 512   # tokens máximos por par (query, chunk)
    top_k_after_rerank: int = 5      # chunks finais enviados ao LLM após re-ranking

    # Long Context
    long_context_max_tokens: int = 8000

    # Segurança
    secret_key: str = "dev_secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
