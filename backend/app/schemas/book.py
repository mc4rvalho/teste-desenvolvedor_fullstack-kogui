from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImagePublic(BaseModel):
    id_imagem_livro: int
    caminho: str
    ordem: int

    model_config = ConfigDict(from_attributes=True)


class BookAuthorPublic(BaseModel):
    id_usuario: int
    nome: str

    model_config = ConfigDict(from_attributes=True)


class BookPublic(BaseModel):
    id_livro: int
    nome: str
    descricao: str
    disponivel: bool
    id_usuario: int
    criado_em: datetime
    atualizado_em: datetime
    autor: BookAuthorPublic
    imagens: list[ImagePublic]

    model_config = ConfigDict(from_attributes=True)


class AutocompletePublic(BaseModel):
    titulos: list[str]
    autores: list[str]
