from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.api.dependencies import require_profiles
from app.api.writer import update_book
from app.core.database import get_db
from app.core.security import hash_password
from app.models.book import Livro
from app.models.user import PerfilUsuario, Usuario
from app.schemas.book import BookPublic
from app.schemas.user import UserPublic, WriterRegistration

router = APIRouter(
    prefix="/api/backoffice",
    tags=["BackOffice"],
    dependencies=[Depends(require_profiles(PerfilUsuario.BACKOFFICE))],
)


@router.post("/writers", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_writer(
    payload: WriterRegistration,
    _admin: Usuario = Depends(require_profiles(PerfilUsuario.BACKOFFICE)),
    db: Session = Depends(get_db),
) -> Usuario:
    email = str(payload.email).lower()
    login = payload.login.lower()
    duplicate = db.scalar(
        select(Usuario).where(or_(Usuario.email == email, Usuario.login == login))
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="E-mail ou login já cadastrado.")

    writer = Usuario(
        nome=payload.nome.strip(),
        email=email,
        login=login,
        senha_hash=hash_password(payload.senha),
        perfil=PerfilUsuario.ESCRITOR,
    )
    db.add(writer)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="E-mail ou login já cadastrado.") from exc
    db.refresh(writer)
    return writer


@router.get("/writers", response_model=list[UserPublic])
def list_writers(
    _admin: Usuario = Depends(require_profiles(PerfilUsuario.BACKOFFICE)),
    db: Session = Depends(get_db),
) -> list[Usuario]:
    statement = (
        select(Usuario)
        .where(Usuario.perfil == PerfilUsuario.ESCRITOR)
        .order_by(Usuario.nome)
    )
    return list(db.scalars(statement))


@router.get("/books", response_model=list[BookPublic])
def list_all_books(
    page: int = 1,
    page_size: int = 20,
    _admin: Usuario = Depends(require_profiles(PerfilUsuario.BACKOFFICE)),
    db: Session = Depends(get_db),
) -> list[Livro]:
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=422, detail="Paginação inválida.")
    statement = (
        select(Livro)
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
        .order_by(Livro.criado_em.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(db.scalars(statement).unique())


@router.put("/books/{book_id}", response_model=BookPublic)
async def edit_any_book(
    book_id: int,
    nome: str | None = Form(default=None, max_length=180),
    descricao: str | None = Form(default=None),
    disponivel: bool | None = Form(default=None),
    imagens: list[UploadFile] | None = File(default=None),
    remover_imagem_ids: list[int] | None = Form(default=None),
    _admin: Usuario = Depends(require_profiles(PerfilUsuario.BACKOFFICE)),
    db: Session = Depends(get_db),
) -> Livro:
    book = db.scalar(
        select(Livro)
        .where(Livro.id_livro == book_id)
        .options(selectinload(Livro.imagens))
    )
    if book is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    return await update_book(
        book, db, nome=nome, descricao=descricao, disponivel=disponivel,
        imagens=imagens, remover_imagem_ids=remover_imagem_ids,
    )
