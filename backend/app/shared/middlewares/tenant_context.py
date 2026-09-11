"""Isolamento multi-tenant: toda query de request autenticada passa por aqui.

O banco tem Row-Level Security habilitada nas tabelas com `empresa_id`
(ver migração inicial). As policies leem `current_setting('app.tenant_id')`
e `current_setting('app.is_platform_admin')` — variáveis de sessão Postgres
que só esta dependency define, via `set_config(..., is_local => true)`
(efeito restrito à transação atual). Usa-se `set_config` em vez de
`SET LOCAL <var> = <valor>` porque o comando `SET` do Postgres não aceita
parâmetro bind (`$1`) no lugar do valor — só `set_config`, por ser uma
função comum, aceita. Nenhum módulo deve montar filtro de tenant
manualmente em uma query: esquecer isso em um endpoint novo é exatamente o
tipo de vazamento entre empresas que a RLS existe para impedir mesmo se o
código da aplicação errar.
"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config.database import obter_sessao
from app.shared.security.jwt_claims import Claims, claims_atuais


def sessao_com_tenant(
    sessao: Annotated[Session, Depends(obter_sessao)],
    claims: Annotated[Claims, Depends(claims_atuais)],
) -> Iterator[Session]:
    eh_platform_admin = claims.role == "platform_admin"
    sessao.execute(
        text("SELECT set_config('app.tenant_id', :tenant_id, true)"),
        {"tenant_id": str(claims.tenant_id) if claims.tenant_id else ""},
    )
    sessao.execute(
        text("SELECT set_config('app.is_platform_admin', :flag, true)"),
        {"flag": "true" if eh_platform_admin else "false"},
    )
    yield sessao
