"""
Autenticacao basica — AssistDoc
JWT (15 min) + bcrypt (custo 12) + usuarios em memoria
Preparado para migracao para banco em producao
"""

from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from app.core.config import get_settings

settings = get_settings()

# ── Configuracao de senha ─────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)
bearer_scheme = HTTPBearer()

# ── Usuarios em memoria (substituir por DB no Projeto 2) ──
# Senhas geradas com bcrypt rounds=12
USERS_DB = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("Admin@123"),
        "role": "admin",
        "full_name": "Administrador",
    },
    "aluno": {
        "username": "aluno",
        "hashed_password": pwd_context.hash("Aluno@123"),
        "role": "user",
        "full_name": "Aluno Teste",
    },
}

# ── Modelos ───────────────────────────────────────────────
class TokenData(BaseModel):
    username: str
    role: str

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: str

class UserInfo(BaseModel):
    username: str
    full_name: str
    role: str

# ── Funções de senha ──────────────────────────────────────
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# ── Funções JWT ───────────────────────────────────────────
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)

def decode_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username: str = payload.get("sub")
        role: str = payload.get("role", "user")
        if not username:
            raise HTTPException(status_code=401, detail="Token invalido")
        return TokenData(username=username, role=role)
    except JWTError:
        raise HTTPException(status_code=401, detail="Token expirado ou invalido")

# ── Login ─────────────────────────────────────────────────
def authenticate_user(username: str, password: str):
    user = USERS_DB.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return None
    return user

# ── Dependencias FastAPI ──────────────────────────────────
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> TokenData:
    return decode_token(credentials.credentials)

def require_admin(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return current_user
