import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.faturamento.models import EventoUso
from app.modules.faturamento.schemas import AgregacaoUsoPeriodo


def registrar_calculo_executado(sessao: Session, empresa_id: uuid.UUID, usuario_id: uuid.UUID) -> EventoUso:
    """1 uso cobrável (plano `per_usage`) = 1 cálculo de cota executado —
    decisão de produto validada com o usuário nesta fase de planejamento."""
    evento = EventoUso(empresa_id=empresa_id, usuario_id=usuario_id, tipo_evento="calculo_executado")
    sessao.add(evento)
    sessao.flush()
    return evento


def agregar_uso_periodo(
    sessao: Session, empresa_id: uuid.UUID, inicio: datetime, fim: datetime
) -> AgregacaoUsoPeriodo:
    total = sessao.execute(
        select(func.coalesce(func.sum(EventoUso.quantidade), 0)).where(
            EventoUso.empresa_id == empresa_id,
            EventoUso.ocorrido_em >= inicio,
            EventoUso.ocorrido_em < fim,
        )
    ).scalar_one()
    return AgregacaoUsoPeriodo(empresa_id=empresa_id, inicio=inicio, fim=fim, total_eventos=int(total))
