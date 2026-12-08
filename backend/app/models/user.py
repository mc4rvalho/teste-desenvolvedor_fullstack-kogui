from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Enum as SqlEnum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

EMAIL_TYPE = String(255, collation="NOCASE").with_variant(String(255), "postgresql")
LOGIN_TYPE = String(80, collation="NOCASE").with_variant(String(80), "postgresql")


class PerfilUsuario(str, Enum):
    LEITOR = "LEITOR"
    ESCRITOR = "ESCRITOR"
    BACKOFFICE = "BACKOFFICE"


class Usuario(Base):
    __tablename__ = "Usuario"

    id_usuario: Mapped[int] = mapped_column("IDUsuario", primary_key=True, index=True)
    nome: Mapped[str] = mapped_column("Nome", String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        "Email", EMAIL_TYPE, unique=True, index=True, nullable=False
    )
    login: Mapped[str] = mapped_column(
        "Login", LOGIN_TYPE, unique=True, index=True, nullable=False
    )
    senha_hash: Mapped[str] = mapped_column("SenhaHash", String(255), nullable=False)
    perfil: Mapped[PerfilUsuario] = mapped_column(
        "Perfil", SqlEnum(PerfilUsuario, name="PerfilUsuario"), nullable=False
    )
    ativo: Mapped[bool] = mapped_column("Ativo", Boolean, default=True, nullable=False)
    criado_em: Mapped[datetime] = mapped_column(
        "CriadoEm", DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    livros: Mapped[list["Livro"]] = relationship(back_populates="autor")
    favoritos: Mapped[list["Favorito"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan"
    )
