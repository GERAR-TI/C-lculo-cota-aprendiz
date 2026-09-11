"""Processa `usuario.convidado` — dispara o e-mail de convite via SES.

Stub por enquanto: o fluxo de convite (usuarios/service.py) ainda não
publica nesta fila (isso é trabalho da Fase 3, quando o Cognito e o
`AdminCreateUser` entram no fluxo real de criação de usuário). A infra da
fila já existe desde a Fase 2 para não represar essa mudança depois."""

import logging

logger = logging.getLogger(__name__)


def processar(mensagem: dict) -> None:
    logger.info("TODO (Fase 3): enviar e-mail de convite via SES — mensagem=%s", mensagem)
