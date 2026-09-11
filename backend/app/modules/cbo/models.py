import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CboOcupacao(Base):
    """Base de CBO — global (sem `empresa_id`, sem RLS), editada manualmente
    pelo admin da plataforma. Sem processo automático de atualização (ver
    contexto: scraper removido após o site do MTE passar a exigir captcha)."""

    __tablename__ = "cbo_ocupacoes"

    codigo: Mapped[str] = mapped_column(String(6), primary_key=True)
    titulo: Mapped[str] = mapped_column(String(255), nullable=False)
    exige_formacao_profissional: Mapped[bool] = mapped_column(Boolean, nullable=False)
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    atualizado_por: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("usuarios.id"), nullable=True
    )
