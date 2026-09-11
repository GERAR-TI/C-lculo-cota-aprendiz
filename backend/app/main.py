from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.modules.auditoria.router import router as auditoria_router
from app.modules.cbo.router import router as cbo_router
from app.modules.empresas.router import router as empresas_router
from app.modules.usuarios.router import router as usuarios_router
from app.shared.errors.exceptions import ConflitoDados, LimiteExcedido, NaoAutorizado, NaoEncontrado

app = FastAPI(title="Calculadora Cota de Aprendizagem — API")

_STATUS_POR_ERRO = {
    NaoEncontrado: 404,
    NaoAutorizado: 403,
    LimiteExcedido: 409,
    ConflitoDados: 409,
}


@app.exception_handler(NaoEncontrado)
@app.exception_handler(NaoAutorizado)
@app.exception_handler(LimiteExcedido)
@app.exception_handler(ConflitoDados)
def tratar_erro_dominio(_request: Request, exc: Exception) -> JSONResponse:
    status = _STATUS_POR_ERRO[type(exc)]
    return JSONResponse(status_code=status, content={"detail": str(exc)})


app.include_router(empresas_router)
app.include_router(usuarios_router)
app.include_router(cbo_router)
app.include_router(auditoria_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
