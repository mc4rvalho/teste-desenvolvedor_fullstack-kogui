from html import escape
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.book import ImagemLivro, Livro
from app.models.user import PerfilUsuario, Usuario

DEMO_BOOKS = (
    {
        "nome": "O mapa das pequenas coisas",
        "descricao": "Lia aprende que os lugares mais importantes também cabem numa lembrança.",
        "cor": "#a65a62",
    },
    {
        "nome": "Entre o sal e as estrelas",
        "descricao": "Poemas sobre partidas, marés e os caminhos que nos trazem de volta.",
        "cor": "#49717a",
    },
    {
        "nome": "A biblioteca das manhãs",
        "descricao": "Uma pequena livraria guarda histórias que ainda não encontraram seus leitores.",
        "cor": "#bd8950",
    },
)

_IMAGE_LABELS = ("CAPA", "UMA AMOSTRA", "CONTRACAPA")


def _demo_image(title: str, label: str, color: str) -> str:
    safe_title = escape(title)
    safe_label = escape(label)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 800">
<rect width="600" height="800" fill="#f2e7d5"/>
<rect x="28" y="28" width="544" height="744" rx="8" fill="{color}"/>
<circle cx="300" cy="270" r="126" fill="#f2e7d5" opacity=".16"/>
<path d="M115 322c78-75 140-102 185-102s107 27 185 102" fill="none" stroke="#f7eddd" stroke-width="4" opacity=".65"/>
<text x="300" y="148" text-anchor="middle" fill="#f8f0e2" font-family="Georgia,serif" font-size="20" letter-spacing="5">KOGUI · EDIÇÃO INDEPENDENTE</text>
<text x="300" y="470" text-anchor="middle" fill="#fff9eb" font-family="Georgia,serif" font-size="38">{safe_title}</text>
<text x="300" y="535" text-anchor="middle" fill="#f5dfc4" font-family="Arial,sans-serif" font-size="16" letter-spacing="4">{safe_label}</text>
<path d="M230 650h140" stroke="#f5dfc4" stroke-width="2" opacity=".75"/>
</svg>"""


def seed_initial_data(db: Session) -> None:
    """Create the required BackOffice account and repeatable demo catalog data."""
    backoffice = db.scalar(
        select(Usuario).where(Usuario.perfil == PerfilUsuario.BACKOFFICE).limit(1)
    )
    if backoffice is None:
        db.add(
            Usuario(
                nome=settings.backoffice_name,
                email=settings.backoffice_email.lower(),
                login=settings.backoffice_login.lower(),
                senha_hash=hash_password(settings.backoffice_password),
                perfil=PerfilUsuario.BACKOFFICE,
            )
        )

    demo_writer = db.scalar(select(Usuario).where(Usuario.login == "demo_writer"))
    if demo_writer is None:
        demo_writer = Usuario(
            nome="Lia Martins",
            email="lia.martins@example.com",
            login="demo_writer",
            senha_hash=hash_password(settings.demo_writer_password),
            perfil=PerfilUsuario.ESCRITOR,
        )
        db.add(demo_writer)
        db.flush()

    media_root = Path(settings.media_directory) / "demo"
    media_root.mkdir(parents=True, exist_ok=True)

    for book_index, demo in enumerate(DEMO_BOOKS, start=1):
        book = db.scalar(
            select(Livro).where(
                Livro.id_usuario == demo_writer.id_usuario,
                Livro.nome == demo["nome"],
            )
        )
        if book is not None:
            continue

        book = Livro(
            nome=demo["nome"],
            descricao=demo["descricao"],
            disponivel=True,
            id_usuario=demo_writer.id_usuario,
        )
        db.add(book)
        db.flush()

        images: list[ImagemLivro] = []
        for image_index, label in enumerate(_IMAGE_LABELS, start=1):
            filename = f"demo-book-{book_index}-{image_index}.svg"
            (media_root / filename).write_text(
                _demo_image(demo["nome"], label, demo["cor"]), encoding="utf-8"
            )
            images.append(
                ImagemLivro(
                    id_livro=book.id_livro,
                    caminho=f"/media/demo/{filename}",
                    ordem=image_index,
                )
            )
        db.add_all(images)

    db.commit()


def ensure_initial_data() -> None:
    with SessionLocal() as db:
        seed_initial_data(db)
