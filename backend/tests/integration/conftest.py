"""Fixtures de integração contra Postgres local (`docker compose up` em
backend/, com as migrações do Alembic já aplicadas — ver backend/README.md).

Duas conexões propositalmente diferentes:
- `sessao_postgres`: role "postgres" (superuser), usada só para semear dados
  de teste — superuser sempre ignora RLS, então é a única forma prática de
  inserir linhas de tenants diferentes sem já estar sujeito às policies.
- `fabrica_sessao_app`: abre sessões como "app_user" (a mesma role que o
  backend usa em runtime), sujeita à RLS — é contra essa role que os testes
  de isolamento precisam rodar para valer alguma coisa.
"""

from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import settings


def _banco_disponivel(url: str) -> bool:
    try:
        create_engine(url).connect().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _banco_disponivel(settings.migrations_database_url),
    reason="Postgres local indisponível (rode `docker compose up -d` em backend/)",
)


@pytest.fixture
def sessao_postgres() -> Iterator[Session]:
    engine = create_engine(settings.migrations_database_url)
    SessionPostgres = sessionmaker(bind=engine)
    with SessionPostgres() as sessao:
        yield sessao
        sessao.rollback()


@pytest.fixture
def fabrica_sessao_app() -> Iterator[type[Session]]:
    engine = create_engine(settings.database_url)
    SessionApp = sessionmaker(bind=engine)
    yield SessionApp
    engine.dispose()


def definir_contexto_tenant(sessao: Session, tenant_id: str, platform_admin: bool = False) -> None:
    sessao.execute(text("SELECT set_config('app.tenant_id', :v, true)"), {"v": tenant_id})
    sessao.execute(
        text("SELECT set_config('app.is_platform_admin', :v, true)"),
        {"v": "true" if platform_admin else "false"},
    )
