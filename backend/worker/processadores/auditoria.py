"""Processa mensagens `auditoria.registrar` publicadas pela API — grava o
evento sem bloquear a resposta HTTP do endpoint que originou a ação."""

import uuid

from sqlalchemy import text

from app.config.database import SessionLocal
from app.modules.auditoria.schemas import AuditoriaEventoRegistrar
from app.modules.auditoria.service import registrar_evento


def processar(mensagem: dict) -> None:
    dados = AuditoriaEventoRegistrar(
        acao=mensagem["acao"],
        entidade_tipo=mensagem["entidade_tipo"],
        entidade_id=mensagem["entidade_id"],
        detalhes=mensagem.get("detalhes", {}),
        ip_origem=mensagem.get("ip_origem"),
    )
    tenant_id = uuid.UUID(mensagem["tenant_id"]) if mensagem.get("tenant_id") else None
    usuario_id = uuid.UUID(mensagem["usuario_id"])

    with SessionLocal() as sessao:
        # A conexão do worker usa a mesma role sujeita a RLS que a API (ver
        # docker/init-db.sql) — sem definir o contexto de tenant, a própria
        # policy de auditoria_eventos rejeitaria este INSERT.
        sessao.execute(
            text("SELECT set_config('app.tenant_id', :v, true)"),
            {"v": str(tenant_id) if tenant_id else ""},
        )
        sessao.execute(
            text("SELECT set_config('app.is_platform_admin', :v, true)"),
            {"v": "true" if tenant_id is None else "false"},
        )
        registrar_evento(sessao, tenant_id, usuario_id, dados)
        sessao.commit()
