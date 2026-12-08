from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Livro(Base):
    __tablename__ = "Livro"

    id_livro: Mapped[int] = mapped_column("IDLivro", primary_key=True, index=True)
    nome: Mapped[str] = mapped_column("Nome", String(180), nullable=False, index=True)
    descricao: Mapped[str] = mapped_column("Descricao", Text, nullable=False)
    disponivel: Mapped[bool] = mapped_column("Disponivel", Boolean, default=True, nullable=False)
    id_usuario: Mapped[int] = mapped_column(
        "IDUsuario", ForeignKey("Usuario.IDUsuario", ondelete="RESTRICT"), nullable=False
    )
    criado_em: Mapped[datetime] = mapped_column(
        "CriadoEm", DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        "AtualizadoEm", DateTime(timezone=True), server_default=func.now(),
        onupdate=func.now(), nullable=False
    )

    autor: Mapped["Usuario"] = relationship(back_populates="livros")
    imagens: Mapped[list["ImagemLivro"]] = relationship(
        back_populates="livro", cascade="all, delete-orphan", order_by="ImagemLivro.ordem"
    )
    favoritos: Mapped[list["Favorito"]] = relationship(
        back_populates="livro", cascade="all, delete-orphan"
    )


class ImagemLivro(Base):
    __tablename__ = "ImagemLivro"

    id_imagem_livro: Mapped[int] = mapped_column("IDImagemLivro", primary_key=True, index=True)
    id_livro: Mapped[int] = mapped_column(
        "IDLivro", ForeignKey("Livro.IDLivro", ondelete="CASCADE"), nullable=False, index=True
    )
    caminho: Mapped[str] = mapped_column("Caminho", String(500), nullable=False)
    ordem: Mapped[int] = mapped_column("Ordem", Integer, nullable=False)

    livro: Mapped[Livro] = relationship(back_populates="imagens")
