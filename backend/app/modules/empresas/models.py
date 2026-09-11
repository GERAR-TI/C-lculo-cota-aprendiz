import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Empresa(Base):
    """A raiz do tenant. Não carrega `empresa_id` — ela É o tenant."""

    __tablename__ = "empresas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    razao_social: Mapped[str] = mapped_column(String(255), nullable=False)
    cnpj: Mapped[str] = mapped_column(String(14), nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ativa")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Plano(Base):
    """Catálogo de planos, não é por tenant — configurado pelo admin da plataforma."""

    __tablename__ = "planos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    modelo_precificacao: Mapped[str] = mapped_column(String(20), nullable=False)
    preco_base_centavos: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    preco_por_assento_centavos: Mapped[int | None] = mapped_column(Integer, nullable=True)
    preco_por_uso_centavos: Mapped[int | None] = mapped_column(Integer, nullable=True)
    limite_licencas: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Assinatura(Base):
    __tablename__ = "assinaturas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("empresas.id"), nullable=False
    )
    plano_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("planos.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="trial")
    inicio_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    fim_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ciclo_faturamento: Mapped[str] = mapped_column(String(10), nullable=False, default="mensal")


class Licenca(Base):
    __tablename__ = "licencas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("empresas.id"), nullable=False
    )
    assinatura_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assinaturas.id"), nullable=False
    )
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ativa")
    ocupada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revogada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
