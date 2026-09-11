from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.modules.cbo import service
from app.modules.cbo.schemas import CboOcupacaoEscrever, CboOcupacaoLista, CboOcupacaoResposta
from app.shared.middlewares.tenant_context import sessao_com_tenant
from app.shared.security.autorizacao import requer_role
from app.shared.security.jwt_claims import Claims

router = APIRouter(prefix="/cbo", tags=["cbo"])

_Sessao = Annotated[Session, Depends(sessao_com_tenant)]


@router.get("", response_model=CboOcupacaoLista)
def listar_ocupacoes(
    sessao: _Sessao, limite: int = 50, deslocamento: int = 0
) -> CboOcupacaoLista:
    total, itens = service.listar_ocupacoes(sessao, limite, deslocamento)
    return CboOcupacaoLista(total=total, itens=[CboOcupacaoResposta.model_validate(i) for i in itens])


@router.get("/{codigo}", response_model=CboOcupacaoResposta)
def obter_ocupacao(codigo: str, sessao: _Sessao) -> CboOcupacaoResposta:
    return CboOcupacaoResposta.model_validate(service.obter_ocupacao(sessao, codigo))


@router.put("/{codigo}", response_model=CboOcupacaoResposta)
def escrever_ocupacao(
    codigo: str,
    dados: CboOcupacaoEscrever,
    sessao: _Sessao,
    claims: Annotated[Claims, Depends(requer_role("platform_admin"))],
) -> CboOcupacaoResposta:
    ocupacao = service.upsert_ocupacao(sessao, codigo, dados, editado_por=claims.sub)
    sessao.commit()
    return CboOcupacaoResposta.model_validate(ocupacao)


@router.delete("/{codigo}", status_code=204)
def remover_ocupacao(
    codigo: str,
    sessao: _Sessao,
    _claims: Annotated[Claims, Depends(requer_role("platform_admin"))],
) -> None:
    service.remover_ocupacao(sessao, codigo)
    sessao.commit()
