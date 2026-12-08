from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import PerfilUsuario, Usuario


def ensure_backoffice_user() -> None:
    with SessionLocal() as db:
        existing = db.scalar(
            select(Usuario.id_usuario).where(Usuario.perfil == PerfilUsuario.BACKOFFICE).limit(1)
        )
        if existing is not None:
            return

        db.add(
            Usuario(
                nome=settings.backoffice_name,
                email=settings.backoffice_email,
                login=settings.backoffice_login,
                senha_hash=hash_password(settings.backoffice_password),
                perfil=PerfilUsuario.BACKOFFICE,
            )
        )
        db.commit()
