from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

# Importa os modelos para popular Base.metadata (autogenerate/checagem).
from app.config.settings import settings
from app.db.base import Base
from app.modules.auditoria import models as _auditoria_models  # noqa: F401
from app.modules.cbo import models as _cbo_models  # noqa: F401
from app.modules.empresas import models as _empresas_models  # noqa: F401
from app.modules.faturamento import models as _faturamento_models  # noqa: F401
from app.modules.usuarios import models as _usuarios_models  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.migrations_database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=settings.migrations_database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
