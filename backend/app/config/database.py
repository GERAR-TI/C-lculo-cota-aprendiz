"""Sessão de banco local (SQLAlchemy + psycopg), usada nas Fases 0-1.

Na Fase 2 (infra AWS), a Lambda de API troca esta implementação por uma
baseada em RDS Data API (evita pool de conexões TCP concorrente vindo de
Lambda) — a interface `obter_sessao` é o que o resto do app depende, não os
detalhes de como a sessão é aberta.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def obter_sessao() -> Iterator[Session]:
    with SessionLocal() as sessao:
        yield sessao
