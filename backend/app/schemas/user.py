from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.user import PerfilUsuario


class ReaderRegistration(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    login: str = Field(min_length=3, max_length=80, pattern=r"^[A-Za-z0-9_.-]+$")
    senha: str = Field(min_length=8, max_length=128)

    @field_validator("nome", "login", mode="before")
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class WriterRegistration(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    login: str = Field(min_length=3, max_length=80, pattern=r"^[A-Za-z0-9_.-]+$")
    senha: str = Field(min_length=8, max_length=128)

    @field_validator("nome", "login", mode="before")
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class UserPublic(BaseModel):
    id_usuario: int
    nome: str
    email: EmailStr
    login: str
    perfil: PerfilUsuario
    ativo: bool

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    identificador: str = Field(min_length=1, max_length=255)
    senha: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UserPublic
