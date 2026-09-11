import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.modules.usuarios import service
from app.modules.usuarios.schemas import UsuarioConvidar, UsuarioResposta
from app.shared.errors.exceptions import NaoAutorizado
from app.shared.middlewares.tenant_context import sessao_com_tenant
from app.shared.security.autorizacao import requer_role
from app.shared.security.jwt_claims import Claims

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

_Sessao = Annotated[Session, Depends(sessao_com_tenant)]


class AlterarStatusPayload(BaseModel):
    status: Literal["ativo", "inativo"]


@router.post("", response_model=UsuarioResposta, status_code=201)
def convidar_usuario(
    dados: UsuarioConvidar,
    sessao: _Sessao,
    claims: Annotated[Claims, Depends(requer_role("empresa_admin"))],
) -> UsuarioResposta:
    if claims.tenant_id is None:
        raise NaoAutorizado("Admin de empresa sem tenant associado")
    usuario = service.convidar_usuario(sessao, claims.tenant_id, dados)
    sessao.commit()
    return UsuarioResposta.model_validate(usuario)


@router.get("", response_model=list[UsuarioResposta])
def listar_usuarios(sessao: _Sessao) -> list[UsuarioResposta]:
    return [UsuarioResposta.model_validate(u) for u in service.listar_usuarios_da_empresa(sessao)]


@router.patch("/{usuario_id}/status", response_model=UsuarioResposta)
def alterar_status_usuario(
    usuario_id: uuid.UUID,
    payload: AlterarStatusPayload,
    sessao: _Sessao,
    _claims: Annotated[Claims, Depends(requer_role("empresa_admin"))],
) -> UsuarioResposta:
    usuario = service.alterar_status_usuario(sessao, usuario_id, payload.status)
    sessao.commit()
    return UsuarioResposta.model_validate(usuario)
