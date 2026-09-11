from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarativa comum a todos os modelos — importada pelo Alembic
    para popular o metadata usado em autogenerate/migrações."""
