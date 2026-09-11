"""Extração das claims do token do usuário autenticado.

Na Fase 2 (Cognito + API Gateway em produção), o JWT authorizer do API
Gateway já valida a assinatura antes da requisição chegar à Lambda — o
backend só precisa ler as claims (`sub`, `custom:tenant_id`, `custom:role`)
já verificadas. Localmente (sem Cognito), este módulo decodifica o token sem
verificar assinatura, apenas para desenvolvimento/teste; ISSO NÃO É SEGURO
FORA DE `ambiente == "local"` e deve ganhar verificação real via JWKS do
Cognito antes de qualquer ambiente exposto (homolog/prod) passar a chamar a
Lambda diretamente em vez de via API Gateway.
"""

import uuid
from dataclasses import dataclass
from typing import Annotated

from fastapi import Header, HTTPException
from jose import JWTError, jwt

ROLES_VALIDOS = {"platform_admin", "empresa_admin", "usuario"}


@dataclass(frozen=True)
class Claims:
    sub: uuid.UUID
    email: str
    role: str
    tenant_id: uuid.UUID | None


def _decodificar(token: str) -> Claims:
    try:
        payload = jwt.get_unverified_claims(token)
    except JWTError as erro:
        raise HTTPException(status_code=401, detail="Token inválido") from erro

    role = payload.get("custom:role")
    if role not in ROLES_VALIDOS:
        raise HTTPException(status_code=401, detail="Token sem role válida")

    tenant_id_bruto = payload.get("custom:tenant_id")
    try:
        return Claims(
            sub=uuid.UUID(payload["sub"]),
            email=payload["email"],
            role=role,
            tenant_id=uuid.UUID(tenant_id_bruto) if tenant_id_bruto else None,
        )
    except (KeyError, ValueError) as erro:
        raise HTTPException(status_code=401, detail="Token com claims incompletas") from erro


def claims_atuais(authorization: Annotated[str, Header()]) -> Claims:
    esquema, _, token = authorization.partition(" ")
    if esquema.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Cabeçalho Authorization inválido")
    return _decodificar(token)
