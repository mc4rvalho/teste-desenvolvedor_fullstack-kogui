from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.api.dependencies import require_profiles
from app.core.database import get_db
from app.models.book import ImagemLivro, Livro
from app.models.user import PerfilUsuario, Usuario
from app.schemas.book import BookPublic
from app.services.book_images import remove_book_images, save_book_images

router = APIRouter(
    prefix="/api/writer/books",
    tags=["Área do escritor"],
    dependencies=[Depends(require_profiles(PerfilUsuario.ESCRITOR))],
)


@router.get("", response_model=list[BookPublic])
def list_writer_books(
    user: Usuario = Depends(require_profiles(PerfilUsuario.ESCRITOR)),
    db: Session = Depends(get_db),
) -> list[Livro]:
    statement = (
        select(Livro)
        .where(Livro.id_usuario == user.id_usuario)
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
        .order_by(Livro.criado_em.desc())
    )
    return list(db.scalars(statement).unique())


@router.post("", response_model=BookPublic, status_code=status.HTTP_201_CREATED)
async def create_book(
    nome: str = Form(min_length=1, max_length=180),
    descricao: str = Form(min_length=1),
    disponivel: bool = Form(default=True),
    imagens: list[UploadFile] = File(...),
    user: Usuario = Depends(require_profiles(PerfilUsuario.ESCRITOR)),
    db: Session = Depends(get_db),
) -> Livro:
    if not nome.strip() or not descricao.strip():
        raise HTTPException(status_code=422, detail="Nome e descrição são obrigatórios.")
    stored_paths = await save_book_images(imagens)
    book = Livro(nome=nome.strip(), descricao=descricao.strip(), disponivel=disponivel,
                 id_usuario=user.id_usuario)
    db.add(book)
    try:
        db.flush()
        db.add_all(
            ImagemLivro(id_livro=book.id_livro, caminho=path, ordem=index)
            for index, path in enumerate(stored_paths, start=1)
        )
        db.commit()
    except Exception:
        db.rollback()
        remove_book_images(stored_paths)
        raise
    return db.scalar(
        select(Livro)
        .where(Livro.id_livro == book.id_livro)
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
    )


async def update_book(
    book: Livro,
    db: Session,
    *,
    nome: str | None,
    descricao: str | None,
    disponivel: bool | None,
    imagens: list[UploadFile] | None,
    remover_imagem_ids: list[int] | None = None,
) -> Livro:
    if nome is not None:
        if not nome.strip():
            raise HTTPException(status_code=422, detail="O nome do livro é obrigatório.")
        book.nome = nome.strip()
    if descricao is not None:
        if not descricao.strip():
            raise HTTPException(status_code=422, detail="A descrição do livro é obrigatória.")
        book.descricao = descricao.strip()
    if disponivel is not None:
        book.disponivel = disponivel

    images_to_remove = set(remover_imagem_ids or [])
    existing_images = list(book.imagens)
    existing_ids = {image.id_imagem_livro for image in existing_images}
    if not images_to_remove.issubset(existing_ids):
        raise HTTPException(status_code=422, detail="Uma ou mais imagens não pertencem a este livro.")

    retained_images = [
        image for image in existing_images if image.id_imagem_livro not in images_to_remove
    ]
    incoming_images = [image for image in (imagens or []) if image.filename]
    if len(retained_images) + len(incoming_images) < 3:
        raise HTTPException(
            status_code=422,
            detail="O livro precisa manter pelo menos 3 imagens. Adicione imagens ou desfaça remoções.",
        )

    old_paths = [image.caminho for image in existing_images if image.id_imagem_livro in images_to_remove]
    new_paths: list[str] = []
    if incoming_images:
        new_paths = await save_book_images(incoming_images, minimum=0)
    book.imagens = retained_images + [
        ImagemLivro(caminho=path) for path in new_paths
    ]
    for order, image in enumerate(book.imagens, start=1):
        image.ordem = order

    try:
        db.commit()
    except Exception:
        db.rollback()
        remove_book_images(new_paths)
        raise
    remove_book_images(old_paths)
    return db.scalar(
        select(Livro)
        .where(Livro.id_livro == book.id_livro)
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
    )


@router.put("/{book_id}", response_model=BookPublic)
async def edit_writer_book(
    book_id: int,
    nome: str | None = Form(default=None, max_length=180),
    descricao: str | None = Form(default=None),
    disponivel: bool | None = Form(default=None),
    imagens: list[UploadFile] | None = File(default=None),
    remover_imagem_ids: list[int] | None = Form(default=None),
    user: Usuario = Depends(require_profiles(PerfilUsuario.ESCRITOR)),
    db: Session = Depends(get_db),
) -> Livro:
    book = db.scalar(
        select(Livro)
        .where(Livro.id_livro == book_id)
        .options(selectinload(Livro.imagens))
    )
    if book is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    if book.id_usuario != user.id_usuario:
        raise HTTPException(status_code=403, detail="Você só pode editar seus próprios livros.")
    return await update_book(
        book, db, nome=nome, descricao=descricao, disponivel=disponivel,
        imagens=imagens, remover_imagem_ids=remover_imagem_ids,
    )


@router.patch("/{book_id}/visibility", response_model=BookPublic)
def set_book_visibility(
    book_id: int,
    disponivel: bool = Form(...),
    user: Usuario = Depends(require_profiles(PerfilUsuario.ESCRITOR)),
    db: Session = Depends(get_db),
) -> Livro:
    book = db.scalar(
        select(Livro)
        .where(Livro.id_livro == book_id)
        .options(joinedload(Livro.autor), selectinload(Livro.imagens))
    )
    if book is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    if book.id_usuario != user.id_usuario:
        raise HTTPException(status_code=403, detail="Você só pode alterar seus próprios livros.")
    book.disponivel = disponivel
    db.commit()
    return book
