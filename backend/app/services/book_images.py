from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

MAX_IMAGE_SIZE = 5 * 1024 * 1024
MINIMUM_BOOK_IMAGES = 3
_IMAGE_TYPES = {
    "image/jpeg": (".jpg", lambda data: data.startswith(b"\xff\xd8\xff")),
    "image/png": (".png", lambda data: data.startswith(b"\x89PNG\r\n\x1a\n")),
    "image/webp": (".webp", lambda data: data.startswith(b"RIFF") and data[8:12] == b"WEBP"),
}


def media_path() -> Path:
    path = Path(settings.media_directory)
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_book_images(
    files: list[UploadFile], *, minimum: int = MINIMUM_BOOK_IMAGES
) -> list[str]:
    if len(files) < minimum:
        raise HTTPException(
            status_code=422,
            detail=f"Envie pelo menos {minimum} imagem(ns).",
        )

    saved_paths: list[Path] = []
    public_paths: list[str] = []
    try:
        for file in files:
            content = await file.read(MAX_IMAGE_SIZE + 1)
            if len(content) > MAX_IMAGE_SIZE:
                raise HTTPException(status_code=413, detail="Cada imagem deve ter até 5 MB.")
            image_type = _IMAGE_TYPES.get(file.content_type or "")
            if image_type is None or not image_type[1](content):
                raise HTTPException(
                    status_code=422,
                    detail="Formato inválido. Envie imagens JPEG, PNG ou WEBP.",
                )

            extension = image_type[0]
            filename = f"{uuid4().hex}{extension}"
            destination = media_path() / filename
            destination.write_bytes(content)
            saved_paths.append(destination)
            public_paths.append(f"/media/{filename}")
        return public_paths
    except Exception:
        for path in saved_paths:
            path.unlink(missing_ok=True)
        raise


def remove_book_images(paths: list[str]) -> None:
    root = media_path().resolve()
    for public_path in paths:
        relative_path = public_path.removeprefix("/media/")
        candidate = (root / relative_path).resolve()
        if candidate != root and root in candidate.parents:
            candidate.unlink(missing_ok=True)
