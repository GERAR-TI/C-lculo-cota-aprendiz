import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.modules.empresas import service
from app.modules.empresas.schemas import (
    AssinaturaCriar,
    AssinaturaResposta,
    EmpresaCriar,
    EmpresaResposta,
)
from app.shared.middlewares.tenant_context import sessao_com_tenant
from app.shared.security.autorizacao import requer_role
from app.shared.security.jwt_claims import Claims

router = APIRouter(prefix="/empresas", tags=["empresas"])

_Sessao = Annotated[Session, Depends(sessao_com_tenant)]
# Gestão de empresas/planos/licenciamento é ação do admin da plataforma —
# nunca de um admin de empresa individual.
_PlatformAdmin = Annotated[Claims, Depends(requer_role("platform_admin"))]


class AlterarStatusPayload(BaseModel):
    status: Literal["ativa", "inativa", "suspensa"]


@router.post("", response_model=EmpresaResposta, status_code=201)
def criar_empresa(dados: EmpresaCriar, sessao: _Sessao, _claims: _PlatformAdmin) -> EmpresaResposta:
    empresa = service.criar_empresa(sessao, dados)
    sessao.commit()
    return EmpresaResposta.model_validate(empresa)


@router.get("", response_model=list[EmpresaResposta])
def listar_empresas(sessao: _Sessao, _claims: _PlatformAdmin) -> list[EmpresaResposta]:
    return [EmpresaResposta.model_validate(e) for e in service.listar_empresas(sessao)]


@router.patch("/{empresa_id}/status", response_model=EmpresaResposta)
def alterar_status_empresa(
    empresa_id: uuid.UUID, payload: AlterarStatusPayload, sessao: _Sessao, _claims: _PlatformAdmin
) -> EmpresaResposta:
    empresa = service.alterar_status_empresa(sessao, empresa_id, payload.status)
    sessao.commit()
    return EmpresaResposta.model_validate(empresa)


@router.post("/assinaturas", response_model=AssinaturaResposta, status_code=201)
def criar_assinatura(dados: AssinaturaCriar, sessao: _Sessao, _claims: _PlatformAdmin) -> AssinaturaResposta:
    assinatura = service.criar_assinatura(sessao, dados)
    sessao.commit()
    return AssinaturaResposta.model_validate(assinatura)
