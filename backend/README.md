# Backend — Calculadora Cota de Aprendizagem

API multi-tenant (FastAPI + Postgres) para a versão SaaS da calculadora.
Ver `.claude/docs/estrutura-pastas.md` para a convenção de organização por
domínio e o plano de arquitetura completo (infra AWS nas fases seguintes).

## Setup local

```bash
cd backend
cp .env.example .env
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

docker compose up -d          # Postgres local + role app_user (docker/init-db.sql)
alembic upgrade head          # cria schema + RLS (roda como "postgres", ver .env)

python -m scripts.importar_cbo_json   # popula cbo_ocupacoes a partir do cbo.json atual do frontend

uvicorn app.main:app --reload --port 8000
```

## Testes

```bash
pytest                        # unit + integration (integration pula sozinho se o Postgres local não estiver de pé)
```

`tests/integration/test_rls_isolamento.py` é o teste mais importante deste
módulo: prova que a Row-Level Security realmente isola tenants — inclusive
o caso de "ninguém chamou o middleware de tenant", que deve negar tudo por
padrão em vez de vazar.

## Autenticação local (sem Cognito)

`app/shared/security/jwt_claims.py` decodifica o JWT do header
`Authorization: Bearer <token>` **sem verificar assinatura** — aceitável só
em `ambiente=local`, porque não há Cognito rodando localmente. Um token de
teste pode ser gerado com qualquer biblioteca JWT, contendo pelo menos:

```json
{
  "sub": "<uuid>",
  "email": "admin@exemplo.com",
  "custom:role": "platform_admin",
  "custom:tenant_id": null
}
```

Na Fase 2 (Cognito real via API Gateway), a verificação de assinatura passa
a acontecer no próprio API Gateway antes da requisição chegar à Lambda.
