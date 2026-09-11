import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.cbo.models import CboOcupacao
from app.modules.cbo.schemas import CboOcupacaoEscrever
from app.shared.errors.exceptions import NaoEncontrado


def listar_ocupacoes(sessao: Session, limite: int = 50, deslocamento: int = 0) -> tuple[int, list[CboOcupacao]]:
    total = sessao.execute(select(func.count()).select_from(CboOcupacao)).scalar_one()
    itens = list(
        sessao.execute(
            select(CboOcupacao).order_by(CboOcupacao.codigo).limit(limite).offset(deslocamento)
        ).scalars()
    )
    return total, itens


def obter_ocupacao(sessao: Session, codigo: str) -> CboOcupacao:
    ocupacao = sessao.get(CboOcupacao, codigo)
    if ocupacao is None:
        raise NaoEncontrado(f"Ocupação CBO {codigo} não encontrada")
    return ocupacao


def upsert_ocupacao(
    sessao: Session, codigo: str, dados: CboOcupacaoEscrever, editado_por: uuid.UUID
) -> CboOcupacao:
    ocupacao = sessao.get(CboOcupacao, codigo)
    if ocupacao is None:
        ocupacao = CboOcupacao(codigo=codigo)
        sessao.add(ocupacao)
    ocupacao.titulo = dados.titulo
    ocupacao.exige_formacao_profissional = dados.exige_formacao_profissional
    ocupacao.atualizado_por = editado_por
    sessao.flush()
    return ocupacao


def remover_ocupacao(sessao: Session, codigo: str) -> None:
    ocupacao = obter_ocupacao(sessao, codigo)
    sessao.delete(ocupacao)
    sessao.flush()
