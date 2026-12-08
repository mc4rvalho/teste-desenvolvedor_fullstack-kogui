from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401 - registra as entidades no metadata do SQLAlchemy
from app.api.auth import router as auth_router
from app.api.backoffice import router as backoffice_router
from app.api.books import router as books_router
from app.api.favorites import router as favorites_router
from app.api.writer import router as writer_router
from app.core.config import settings
from app.core.initial_data import ensure_initial_data
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    ensure_initial_data()
    yield

app = FastAPI(
    title="Plataforma de Publicação de Livros",
    description="API para leitores, escritores e equipe de BackOffice.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(backoffice_router)
app.include_router(books_router)
app.include_router(favorites_router)
app.include_router(writer_router)

Path(settings.media_directory).mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=settings.media_directory), name="media")


@app.get("/api/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Confirma que a API está em execução."""
    return {"status": "ok"}
