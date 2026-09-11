"""Entrypoint da Lambda consumidora da fila SQS `eventos-assincronos`.

Trigger é a fila (não HTTP), por isso é uma Lambda separada da API — timeout
e concorrência independentes do request/response síncrono (ver
`.claude/docs/estrutura-pastas.md`, seção Infraestrutura)."""

import json
import logging
from typing import Any

from worker.processadores import auditoria, envio_email

logger = logging.getLogger()
logger.setLevel(logging.INFO)

_PROCESSADORES = {
    "usuario.convidado": envio_email.processar,
    "licenca.limite_atingido": envio_email.processar,
    "auditoria.registrar": auditoria.processar,
}


def handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    falhas = []
    for registro in event.get("Records", []):
        message_id = registro["messageId"]
        try:
            corpo = json.loads(registro["body"])
            tipo = corpo["tipo"]
            processador = _PROCESSADORES.get(tipo)
            if processador is None:
                logger.warning("Tipo de evento desconhecido: %s (messageId=%s)", tipo, message_id)
                continue
            processador(corpo["dados"])
        except Exception:
            logger.exception("Falha processando mensagem SQS messageId=%s", message_id)
            falhas.append({"itemIdentifier": message_id})

    # Relata falhas parciais ao SQS (batchItemFailures) — só as mensagens
    # com erro voltam para a fila/DLQ, não o lote inteiro.
    return {"batchItemFailures": falhas}
