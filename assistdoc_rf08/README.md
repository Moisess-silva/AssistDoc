# 📚 AssistDoc

Assistente inteligente de documentos usando **RAG + Long Context** com Groq (Llama 3.3).

> Projeto Final — Disciplina: Construindo Sistemas Inteligentes (IA) | UNIFACISA 2026.1

---

## 🏗️ Arquitetura

```
assistdoc/
├── backend/
│   ├── app/
│   │   ├── api/routes.py        # Endpoints FastAPI
│   │   ├── core/config.py       # Configurações (.env)
│   │   ├── models/schemas.py    # Modelos Pydantic
│   │   └── services/
│   │       ├── ingestion.py     # Upload, chunking, embeddings, Chroma
│   │       ├── rag.py           # RAG, Long Context, roteamento automático
│   │       └── reranker.py      # RF08 — Re-ranking com CrossEncoder
│   ├── data/
│   │   ├── documents/           # Arquivos enviados pelos usuários
│   │   └── chroma_db/           # Vector DB (gerado automaticamente)
│   ├── .env                     # Variáveis de ambiente (NÃO commitar)
│   └── requirements.txt
└── frontend/
    └── index.html               # Interface de chat
```

---

## ⚙️ Como rodar

### 1. Pré-requisitos
- Python 3.10+
- Chave de API do Groq: https://console.groq.com (gratuito)

### 2. Configurar o backend

```bash
cd backend

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env .env.local
# Edite .env e coloque sua GROQ_API_KEY
```

### 3. Rodar o backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

A API estará disponível em:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 4. Abrir o frontend

Abra o arquivo `frontend/index.html` diretamente no navegador.

---

## 🔌 Endpoints da API

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/v1/health` | Status da API |
| POST | `/api/v1/documents/upload` | Upload e indexação de documento |
| GET | `/api/v1/documents` | Listar documentos indexados |
| POST | `/api/v1/ask` | Fazer uma pergunta |

### Exemplo de uso do /ask

```json
POST /api/v1/ask
{
  "question": "Posso trancar uma disciplina depois do prazo?",
  "mode": "auto",
  "document_id": null,
  "conversation_history": []
}
```

---

## 🧠 Modos de operação

| Modo | Quando usar |
|------|-------------|
| **RAG** | Base com muitos documentos — busca os trechos mais relevantes |
| **Long Context** | Análise profunda de um único documento |
| **Auto** | O sistema decide automaticamente (padrão) |

**Regra do roteamento automático:**
- Se um documento foi selecionado → Long Context
- Se a base tem menos de 5 documentos → Long Context
- Caso contrário → RAG

---

## 🛠️ Tecnologias

| Camada | Tecnologia |
|--------|-----------|
| API | FastAPI (Python) |
| LLM | Groq + Llama 3.3 70B |
| Embeddings | multilingual-e5-large (HuggingFace, local) |
| Vector DB | Chroma (local) |
| RAG | LangChain |
| Frontend | HTML + CSS + JS |

---

## 👥 Equipe

- Raissa Santos
- Jose Italo
- Moises Balbino

---

## 📅 Prazo de entrega

**3 de julho de 2026**
