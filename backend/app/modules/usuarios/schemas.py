import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


class UsuarioConvidar(BaseModel):
    email: EmailStr
    nome: str
    role: Literal["empresa_admin", "usuario"] = "usuario"


class UsuarioResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    empresa_id: uuid.UUID | None
    email: str
    nome: str
    role: str
    status: str
    criado_em: datetime
