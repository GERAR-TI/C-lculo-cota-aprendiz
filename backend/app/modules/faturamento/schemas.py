import uuid
from datetime import datetime

from pydantic import BaseModel


class AgregacaoUsoPeriodo(BaseModel):
    empresa_id: uuid.UUID
    inicio: datetime
    fim: datetime
    total_eventos: int
