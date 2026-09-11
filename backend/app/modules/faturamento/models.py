import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class EventoUso(Base):
    """Só relevante para empresas em plano `per_usage`. 1 uso cobrável =
    1 cálculo de cota executado (decisão de produto — ver `faturamento/service.py`)."""

    __tablename__ = "eventos_uso"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()
    )
    empresa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("empresas.id"), nullable=False
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=False
    )
    tipo_evento: Mapped[str] = mapped_column(String(50), nullable=False, default="calculo_executado")
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    ocorrido_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
