from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.api.dependencies import get_current_user, require_profiles
from app.core.database import get_db
from app.models.book import Livro
from app.models.favorite import Favorito
from app.models.user import PerfilUsuario, Usuario
from app.schemas.book import BookPublic

router = APIRouter(
    prefix="/api/favorites",
    tags=["Favoritos"],
    dependencies=[Depends(require_profiles(PerfilUsuario.LEITOR))],
)


@router.get("", response_model=list[BookPublic])
def list_favorites(
    user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[Livro]:
    statement = (
        select(Livro)
        .join(Favorito, Favorito.id_livro == Livro.id_livro)
        .where(Favorito.id_usuario == user.id_usuario, Livro.disponivel.is_(True))
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
        .order_by(Favorito.criado_em.desc())
    )
    return list(db.scalars(statement).unique())


@router.post("/{book_id}", status_code=status.HTTP_201_CREATED)
def add_favorite(
    book_id: int,
    user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    book = db.get(Livro, book_id)
    if book is None or not book.disponivel:
        raise HTTPException(status_code=404, detail="Livro disponível não encontrado.")
    favorite = db.get(Favorito, (user.id_usuario, book_id))
    if favorite is not None:
        return {"detail": "Livro já está nos favoritos."}
    db.add(Favorito(id_usuario=user.id_usuario, id_livro=book_id))
    db.commit()
    return {"detail": "Livro adicionado aos favoritos."}


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    book_id: int,
    user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    favorite = db.get(Favorito, (user.id_usuario, book_id))
    if favorite is None:
        raise HTTPException(status_code=404, detail="Livro não está nos favoritos.")
    db.delete(favorite)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
