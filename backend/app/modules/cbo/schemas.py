from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CboOcupacaoEscrever(BaseModel):
    titulo: str
    exige_formacao_profissional: bool


class CboOcupacaoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    titulo: str
    exige_formacao_profissional: bool
    atualizado_em: datetime


class CboOcupacaoLista(BaseModel):
    total: int
    itens: list[CboOcupacaoResposta] = Field(default_factory=list)
