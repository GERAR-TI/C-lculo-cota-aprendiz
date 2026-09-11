from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.modules.auditoria import service
from app.modules.auditoria.schemas import AuditoriaEventoResposta
from app.shared.middlewares.tenant_context import sessao_com_tenant

router = APIRouter(prefix="/auditoria", tags=["auditoria"])

_Sessao = Annotated[Session, Depends(sessao_com_tenant)]


@router.get("", response_model=list[AuditoriaEventoResposta])
def listar_eventos(sessao: _Sessao, limite: int = 50, deslocamento: int = 0) -> list[AuditoriaEventoResposta]:
    eventos = service.listar_eventos(sessao, limite, deslocamento)
    return [AuditoriaEventoResposta.model_validate(e) for e in eventos]
