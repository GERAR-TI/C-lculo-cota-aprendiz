import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AuditoriaEvento(Base):
    __tablename__ = "auditoria_eventos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    # NULL cobre ações de platform_admin sem empresa associada.
    tenant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("empresas.id"), nullable=True
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=False
    )
    acao: Mapped[str] = mapped_column(String(100), nullable=False)
    entidade_tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    entidade_id: Mapped[str] = mapped_column(String(255), nullable=False)
    detalhes: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    ip_origem: Mapped[str | None] = mapped_column(String(45), nullable=True)
    ocorrido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
