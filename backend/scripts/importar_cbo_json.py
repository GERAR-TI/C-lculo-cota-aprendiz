"""Migração pontual: popula `cbo_ocupacoes` a partir do `cbo.json` estático
atual do frontend. Roda uma única vez (Fase 1); depois disso a base é
editada manualmente pelo admin da plataforma via API (`/cbo`), sem job.

Uso:
    python -m scripts.importar_cbo_json [caminho/para/cbo.json]

Caminho padrão: ../frontend/public/data/cbo.json (relativo a este arquivo).
"""

import json
import sys
from pathlib import Path

from sqlalchemy import text

from app.config.database import SessionLocal

_CAMINHO_PADRAO = Path(__file__).resolve().parent.parent.parent / "frontend" / "public" / "data" / "cbo.json"


def importar(caminho: Path) -> int:
    base = json.loads(caminho.read_text(encoding="utf-8"))
    ocupacoes = base["ocupacoes"]

    with SessionLocal() as sessao:
        for ocupacao in ocupacoes:
            sessao.execute(
                text(
                    """
                    INSERT INTO cbo_ocupacoes (codigo, titulo, exige_formacao_profissional)
                    VALUES (:codigo, :titulo, :exige_formacao_profissional)
                    ON CONFLICT (codigo) DO UPDATE SET
                        titulo = EXCLUDED.titulo,
                        exige_formacao_profissional = EXCLUDED.exige_formacao_profissional,
                        atualizado_em = now()
                    """
                ),
                {
                    "codigo": ocupacao["codigo"],
                    "titulo": ocupacao["titulo"],
                    "exige_formacao_profissional": ocupacao["exigeFormacaoProfissional"],
                },
            )
        sessao.commit()

    return len(ocupacoes)


if __name__ == "__main__":
    caminho = Path(sys.argv[1]) if len(sys.argv) > 1 else _CAMINHO_PADRAO
    total = importar(caminho)
    print(f"{total} ocupações importadas de {caminho}")
