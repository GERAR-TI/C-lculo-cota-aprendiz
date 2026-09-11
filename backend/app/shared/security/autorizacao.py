from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from app.shared.errors.exceptions import NaoAutorizado
from app.shared.security.jwt_claims import Claims, claims_atuais


def requer_role(*roles_permitidas: str) -> Callable[[Claims], Claims]:
    def verificar(claims: Annotated[Claims, Depends(claims_atuais)]) -> Claims:
        if claims.role not in roles_permitidas:
            raise NaoAutorizado(f"Ação restrita a: {', '.join(roles_permitidas)}")
        return claims

    return verificar
