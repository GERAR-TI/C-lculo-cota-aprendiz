import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auditoria.models import AuditoriaEvento
from app.modules.auditoria.schemas import AuditoriaEventoRegistrar


def registrar_evento(
    sessao: Session,
    tenant_id: uuid.UUID | None,
    usuario_id: uuid.UUID,
    dados: AuditoriaEventoRegistrar,
) -> AuditoriaEvento:
    """Registro síncrono, usado quando a chamada já está numa transação de
    escrita (ex.: o próprio módulo que muda o estado grava o evento). Fluxos
    que preferem não bloquear a resposta HTTP publicam em SQS e o worker usa
    esta mesma função (ver Fase 2 — `worker/processadores/auditoria.py`)."""
    evento = AuditoriaEvento(
        tenant_id=tenant_id,
        usuario_id=usuario_id,
        acao=dados.acao,
        entidade_tipo=dados.entidade_tipo,
        entidade_id=dados.entidade_id,
        detalhes=dados.detalhes,
        ip_origem=dados.ip_origem,
    )
    sessao.add(evento)
    sessao.flush()
    return evento


def listar_eventos(sessao: Session, limite: int = 50, deslocamento: int = 0) -> list[AuditoriaEvento]:
    # Sem filtro manual por tenant_id: RLS restringe ao tenant da sessão
    # atual (platform_admin enxerga tudo via policy, ver migração inicial).
    return list(
        sessao.execute(
            select(AuditoriaEvento)
            .order_by(AuditoriaEvento.ocorrido_em.desc())
            .limit(limite)
            .offset(deslocamento)
        ).scalars()
    )
