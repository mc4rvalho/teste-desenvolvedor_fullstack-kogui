from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.api.dependencies import get_optional_user
from app.core.database import get_db
from app.models.book import Livro
from app.models.user import PerfilUsuario, Usuario
from app.schemas.book import AutocompletePublic, BookPublic

router = APIRouter(prefix="/api/books", tags=["Catálogo"])


def _with_book_details(statement):
    return statement.options(joinedload(Livro.autor), selectinload(Livro.imagens))


@router.get("/autocomplete", response_model=AutocompletePublic)
def autocomplete(
    q: str = Query(default="", max_length=120), db: Session = Depends(get_db)
) -> AutocompletePublic:
    if not q.strip():
        return AutocompletePublic(titulos=[], autores=[])
    search = f"%{q.strip()}%"
    titles = db.scalars(
        select(Livro.nome)
        .where(Livro.disponivel.is_(True), Livro.nome.ilike(search))
        .order_by(Livro.nome)
        .limit(8)
    ).all()
    authors = db.scalars(
        select(Usuario.nome)
        .join(Livro, Livro.id_usuario == Usuario.id_usuario)
        .where(Livro.disponivel.is_(True), Usuario.nome.ilike(search))
        .distinct()
        .order_by(Usuario.nome)
        .limit(8)
    ).all()
    return AutocompletePublic(titulos=list(titles), autores=list(authors))


@router.get("", response_model=list[BookPublic])
def list_public_books(
    q: str | None = Query(default=None, max_length=120),
    title: str | None = Query(default=None, max_length=120),
    author: str | None = Query(default=None, max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[Livro]:
    statement = select(Livro).where(Livro.disponivel.is_(True))
    title_filter = title or q
    if title_filter:
        statement = statement.where(Livro.nome.ilike(f"%{title_filter.strip()}%"))
    if author:
        statement = statement.join(Usuario).where(Usuario.nome.ilike(f"%{author.strip()}%"))
    statement = _with_book_details(statement.order_by(Livro.criado_em.desc()))
    return list(db.scalars(statement.offset((page - 1) * page_size).limit(page_size)).unique())


@router.get("/{book_id}", response_model=BookPublic)
def get_public_book(
    book_id: int,
    db: Session = Depends(get_db),
    user: Usuario | None = Depends(get_optional_user),
) -> Livro:
    book = db.scalar(_with_book_details(select(Livro).where(Livro.id_livro == book_id)))
    if book is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    can_view_unavailable = user is not None and (
        user.perfil == PerfilUsuario.BACKOFFICE
        or (user.perfil == PerfilUsuario.ESCRITOR and user.id_usuario == book.id_usuario)
    )
    if not book.disponivel and not can_view_unavailable:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    return book
