from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Favorito(Base):
    __tablename__ = "Favorito"

    id_usuario: Mapped[int] = mapped_column(
        "IDUsuario", ForeignKey("Usuario.IDUsuario", ondelete="CASCADE"), primary_key=True
    )
    id_livro: Mapped[int] = mapped_column(
        "IDLivro", ForeignKey("Livro.IDLivro", ondelete="CASCADE"), primary_key=True
    )
    criado_em: Mapped[datetime] = mapped_column(
        "CriadoEm", DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="favoritos")
    livro: Mapped["Livro"] = relationship(back_populates="favoritos")
