from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import PerfilUsuario, Usuario
from app.schemas.user import LoginRequest, ReaderRegistration, TokenResponse, UserPublic

router = APIRouter(prefix="/api/auth", tags=["Autenticação"])


@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register_reader(payload: ReaderRegistration, db: Session = Depends(get_db)) -> Usuario:
    email = str(payload.email).lower()
    login = payload.login.lower()
    duplicate = db.scalar(
        select(Usuario).where(or_(Usuario.email == email, Usuario.login == login))
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="E-mail ou login já cadastrado.")

    user = Usuario(
        nome=payload.nome.strip(),
        email=email,
        login=login,
        senha_hash=hash_password(payload.senha),
        perfil=PerfilUsuario.LEITOR,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="E-mail ou login já cadastrado.") from exc
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    identifier = payload.identificador.strip()
    user = db.scalar(
        select(Usuario).where(
            or_(Usuario.login == identifier.lower(), Usuario.email == identifier.lower())
        )
    )
    if user is None or not user.ativo or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login ou senha inválidos.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(str(user.id_usuario)), usuario=user)


@router.get("/me", response_model=UserPublic)
def get_me(user: Usuario = Depends(get_current_user)) -> Usuario:
    return user
