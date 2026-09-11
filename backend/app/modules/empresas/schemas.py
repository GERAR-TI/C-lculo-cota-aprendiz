import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EmpresaCriar(BaseModel):
    razao_social: str
    cnpj: str


class EmpresaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    razao_social: str
    cnpj: str
    status: str
    criado_em: datetime


class AssinaturaCriar(BaseModel):
    empresa_id: uuid.UUID
    plano_id: uuid.UUID
    ciclo_faturamento: str = "mensal"


class AssinaturaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    empresa_id: uuid.UUID
    plano_id: uuid.UUID
    status: str
    ciclo_faturamento: str


class LicencaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    empresa_id: uuid.UUID
    assinatura_id: uuid.UUID
    usuario_id: uuid.UUID | None
    status: str
