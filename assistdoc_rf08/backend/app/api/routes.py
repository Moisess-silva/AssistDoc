import os
import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from app.models.schemas import (
    AskRequest, AskResponse,
    DocumentListResponse, DocumentInfo,
    HealthResponse,
)
from app.services.ingestion import index_document, list_documents, get_total_chunks
from app.services.rag import answer_question
from app.services.auth import (
    authenticate_user, create_access_token,
    get_current_user, require_admin,
    LoginRequest, TokenResponse, UserInfo, TokenData,
)
from app.core.config import get_settings

settings = get_settings()
router = APIRouter()

UPLOAD_DIR = Path("./data/documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.get("/health", response_model=HealthResponse, tags=["Status"])
def health():
    docs = list_documents()
    return HealthResponse(status="ok", total_documents=len(docs), total_chunks=get_total_chunks())


@router.post("/auth/login", response_model=TokenResponse, tags=["Autenticacao"])
def login(request: LoginRequest):
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="Usuario ou senha incorretos",
                            headers={"WWW-Authenticate": "Bearer"})
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return TokenResponse(access_token=token,
                         expires_in=settings.access_token_expire_minutes * 60,
                         role=user["role"])


@router.get("/auth/me", response_model=UserInfo, tags=["Autenticacao"])
def me(current_user: TokenData = Depends(get_current_user)):
    from app.services.auth import USERS_DB
    user = USERS_DB.get(current_user.username, {})
    return UserInfo(username=current_user.username,
                    full_name=user.get("full_name", current_user.username),
                    role=current_user.role)


@router.post("/documents/upload", response_model=DocumentInfo, tags=["Documentos"])
async def upload_document(file: UploadFile = File(...),
                           current_user: TokenData = Depends(get_current_user)):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Formato '{ext}' nao suportado.")
    save_path = UPLOAD_DIR / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        doc_info = index_document(str(save_path), file.filename)
    except Exception as e:
        os.remove(save_path)
        raise HTTPException(status_code=500, detail=f"Erro ao indexar: {str(e)}")
    return DocumentInfo(**doc_info)


@router.get("/documents", response_model=DocumentListResponse, tags=["Documentos"])
def get_documents(current_user: TokenData = Depends(get_current_user)):
    docs = list_documents()
    return DocumentListResponse(documents=[DocumentInfo(**d) for d in docs], total=len(docs))


@router.post("/ask", response_model=AskResponse, tags=["Chat"])
def ask(request: AskRequest, current_user: TokenData = Depends(get_current_user)):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="A pergunta nao pode estar vazia.")
    try:
        return answer_question(question=request.question, mode=request.mode,
                               document_id=request.document_id,
                               history=request.conversation_history)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro: {str(e)}")


@router.get("/admin/users", tags=["Admin"])
def list_users(current_user: TokenData = Depends(require_admin)):
    from app.services.auth import USERS_DB
    return [{"username": u["username"], "role": u["role"], "full_name": u["full_name"]}
            for u in USERS_DB.values()]
