"""Sessão de banco: psycopg local (Fases 0-1) ou RDS Data API (Fase 2+).

A Lambda de API nunca entra na VPC do Aurora (ver `infra/modules/aurora`) —
isso é o que evita precisar de NAT Gateway, o maior custo fixo de um setup
serverless de baixo tráfego. Sem estar na VPC, uma conexão TCP direta
(psycopg) para o Aurora é impossível; em homolog/prod o SQLAlchemy conecta
via `aurora-data-api` (dialeto `postgresql+auroradataapi`), que fala com o
Aurora por chamada HTTPS assinada por IAM, não por socket TCP.

`obter_sessao` é a única interface que o resto do app depende — os módulos
de domínio não sabem (nem devem saber) qual das duas implementações está
ativa.
"""

from collections.abc import Iterator
from urllib.parse import quote_plus

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings


def _construir_engine() -> Engine:
    if settings.ambiente == "local":
        return create_engine(settings.database_url, pool_pre_ping=True)

    if not settings.aurora_cluster_arn or not settings.aurora_secret_arn:
        raise RuntimeError(
            "COTA_AURORA_CLUSTER_ARN e COTA_AURORA_SECRET_ARN são obrigatórios "
            f"fora de ambiente local (ambiente={settings.ambiente!r})"
        )

    url = (
        f"postgresql+auroradataapi://:@/{quote_plus(settings.database_name)}"
        f"?aurora_cluster_arn={quote_plus(settings.aurora_cluster_arn)}"
        f"&secret_arn={quote_plus(settings.aurora_secret_arn)}"
    )
    # Data API não usa conexões TCP persistentes — não há pool a gerenciar.
    return create_engine(url)


engine = _construir_engine()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def obter_sessao() -> Iterator[Session]:
    with SessionLocal() as sessao:
        yield sessao
