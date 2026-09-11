import json

from worker import handler as handler_module


def test_roteia_mensagem_para_processador_correto(monkeypatch) -> None:
    chamadas = []
    monkeypatch.setitem(
        handler_module._PROCESSADORES, "usuario.convidado", lambda dados: chamadas.append(dados)
    )

    evento = {
        "Records": [
            {
                "messageId": "m1",
                "body": json.dumps({"tipo": "usuario.convidado", "dados": {"email": "a@ex.com"}}),
            }
        ]
    }

    resultado = handler_module.handler(evento, None)

    assert resultado == {"batchItemFailures": []}
    assert chamadas == [{"email": "a@ex.com"}]


def test_falha_no_processador_vira_batch_item_failure(monkeypatch) -> None:
    def processador_com_erro(_dados: dict) -> None:
        raise RuntimeError("boom")

    monkeypatch.setitem(handler_module._PROCESSADORES, "usuario.convidado", processador_com_erro)

    evento = {
        "Records": [
            {"messageId": "m1", "body": json.dumps({"tipo": "usuario.convidado", "dados": {}})},
        ]
    }

    resultado = handler_module.handler(evento, None)

    assert resultado == {"batchItemFailures": [{"itemIdentifier": "m1"}]}


def test_tipo_desconhecido_e_ignorado_sem_falhar(monkeypatch) -> None:
    evento = {
        "Records": [
            {"messageId": "m1", "body": json.dumps({"tipo": "tipo.inexistente", "dados": {}})},
        ]
    }

    resultado = handler_module.handler(evento, None)

    assert resultado == {"batchItemFailures": []}
