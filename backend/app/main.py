from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401 - registra as entidades no metadata do SQLAlchemy
from app.api.auth import router as auth_router
from app.core.initial_data import ensure_backoffice_user
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    ensure_backoffice_user()
    yield

app = FastAPI(
    title="Plataforma de Publicação de Livros",
    description="API para leitores, escritores e equipe de BackOffice.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)


@app.get("/api/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Confirma que a API está em execução."""
    return {"status": "ok"}
