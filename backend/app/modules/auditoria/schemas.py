import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditoriaEventoRegistrar(BaseModel):
    acao: str
    entidade_tipo: str
    entidade_id: str
    detalhes: dict = {}
    ip_origem: str | None = None


class AuditoriaEventoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tenant_id: uuid.UUID | None
    usuario_id: uuid.UUID
    acao: str
    entidade_tipo: str
    entidade_id: str
    detalhes: dict
    ocorrido_em: datetime
