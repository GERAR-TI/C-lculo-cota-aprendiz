"""Entrypoint da Lambda de API (Fase 2) — adapta o app FastAPI ao evento do
API Gateway via Mangum. Não usado nas Fases 0-1 (backend local via uvicorn)."""

from mangum import Mangum

from app.main import app

handler = Mangum(app)
