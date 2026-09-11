# Handoff — Migração para SaaS multi-tenant (AWS)

Este arquivo existe para uma sessão nova do Claude Code (rodando no checkout
GitLab) retomar o trabalho sem perder contexto. Leia isto primeiro; os
detalhes de arquitetura completos estão no plano original em
`~/.claude/plans/vou-precisar-alterar-a-wobbly-hippo.md` (arquivo local do
usuário, fora do repo — peça pra ele se precisar do texto completo).

## Contexto

O projeto está migrando de uma calculadora client-side (Angular puro, sem
backend) para um SaaS multi-tenant na AWS, com admin de plataforma
(gerencia empresas/licenças/precificação) e admin de empresa (gerencia
usuários da própria empresa). Requisito não-negociável: **baixo custo**,
dado uso esporádico — por isso tudo é serverless.

Decisões fechadas (não reabrir sem motivo forte):
- Backend: **Python + FastAPI**
- Compute: **100% serverless** (Lambda)
- Banco: **Aurora Serverless v2 (Postgres)**, sem VPC/NAT — acesso via
  **RDS Data API** (não psycopg direto — a Lambda de API fica fora da VPC
  do Aurora de propósito, pra evitar NAT Gateway)
- Multi-tenancy: **schema único + `tenant_id`**, isolado por **Row-Level
  Security** do Postgres (não schema-per-tenant)
- Precificação: **per_seat e per_usage configuráveis por empresa**; 1 uso
  cobrável = 1 cálculo de cota executado
- Auth: **AWS Cognito** (User Pool único, custom attributes
  `tenant_id`/`role`)
- Assíncrono: **SQS** para email/notificação/auditoria
- **Scraper de CBO foi removido** — o site do MTE passou a exigir captcha;
  a base agora é editada manualmente pelo admin da plataforma
- Frontend: vai migrar do Cloudflare Pages para **S3 + CloudFront**
  (Fase 3) — **DNS continua na Cloudflare**, só repontado

## Progresso por fase

### Fase 0 — Preparação (concluída)
- Scraper removido (`scraper/`, `infra/lambda.tf`, `infra/iam.tf`,
  `infra/eventbridge.tf`, variáveis `github_*` que só ele usava)
- `.claude/docs/estrutura-pastas.md` e `codigo-limpo.md` atualizados de
  Node.js/TS (decisão antiga, nunca implementada) para Python/FastAPI

### Fase 1 — Backend local (concluída)
- `backend/` criado: FastAPI organizado por domínio
  (`app/modules/{empresas,usuarios,cbo,auditoria,faturamento}`)
- Schema completo + RLS em `backend/app/db/migrations/versions/0001_schema_inicial.py`
- Isolamento multi-tenant via `SET`/`set_config` de `app.tenant_id` e
  `app.is_platform_admin` por request (`shared/middlewares/tenant_context.py`)
- **Verificado de verdade**: migrations aplicadas contra Postgres local
  (Docker), 2696 ocupações do `cbo.json` atual importadas, testes de
  integração provando isolamento RLS entre tenants (inclusive o caso
  "ninguém chamou o middleware" → nega tudo por padrão), smoke test HTTP
  manual (criar empresa, listar CBO) — que pegou e corrigiu um bug real:
  `Annotated` com dois `Depends()` empilhados no FastAPI só respeita o
  último (`empresas/router.py` tinha esse bug, corrigido)
- `backend/worker/` (consumidor SQS) — processador de auditoria funcional,
  stub de e-mail (fluxo real de convite é Fase 3)

### Fase 2 — Infra AWS homolog (código pronto, NÃO aplicado)
- Módulos OpenTofu em `infra/modules/{aurora,cognito,sqs,api-gateway,lambda-backend,lambda-worker}`
- `infra/environments/homolog/` instancia tudo
- Lambda de API fica fora da VPC do Aurora — troquei
  `backend/app/config/database.py` pra usar RDS Data API
  (`aurora-data-api`) fora de `ambiente=local`, mesma interface
  `obter_sessao()`
- `requirements.txt` reorganizado: só o que a Lambda precisa em runtime;
  `requirements-local.txt` = + psycopg/alembic/uvicorn (só dev local).
  `boto3`/`botocore` removidos do pacote da Lambda (já vêm no runtime) —
  zip caiu de 43MB pra 13MB (`backend/scripts/empacotar_lambda.sh`)
- **`tofu validate` passa** contra o provider AWS real. **`tofu plan`/`apply`
  NÃO foram rodados** — este ambiente sandboxed bloqueia extração de
  credenciais AWS (classificador de segurança do Claude Code). O usuário
  precisa rodar isso no terminal dele — comandos exatos foram passados a
  ele na conversa (não estão salvos em arquivo; se ele não tiver mais,
  peça pra ele rodar `tofu init`/`plan`/`apply` em
  `infra/environments/homolog/` com backend S3, seguindo o padrão do
  `.github/workflows/tofu.yml` pra nome do bucket de state).
- **Pendências antes do apply**: verificar se `engine_version = "15.4"` em
  `infra/modules/aurora/main.tf` está disponível na região (`sa-east-1`)
  via `aws rds describe-db-engine-versions`.

### CI/CD — `.gitlab-ci.yml` (código pronto, pipeline nunca rodou de verdade)
- Implementado seguindo `.claude/docs/gitlab-pipeline.md`, com duas
  simplificações documentadas no topo do próprio doc: só existe
  `main`+homolog por enquanto (sem branch `homolog` separada nem `prod`),
  e `apply-infra` é manual mesmo em homolog (infra ainda nova)
- `switch-traffic`/`cleanup-old-infra` são **placeholders honestos** —
  blue/green não está implementado nos módulos Terraform ainda
- Lint/format que não existiam antes foram adicionados como pré-requisito
  do estágio `validate`: `ruff` no backend (`backend/pyproject.toml`),
  `prettier --write` aplicado no frontend (24 arquivos, só formatação)
- **Pendência grande**: os pré-requisitos de `.claude/docs/gitlab-prerequisitos.md`
  (branches protegidas, ambientes GitLab, OIDC GitLab↔AWS, variáveis
  `AWS_ROLE_ARN_HOMOLOG`/`TF_STATE_BUCKET_HOMOLOG`/etc.) **não foram
  configurados ainda** — o pipeline não vai rodar de verdade até isso
  existir no projeto GitLab.

## Não feito ainda / próximos passos

1. **Aplicar a infra de homolog na AWS** (usuário roda `tofu apply`)
2. **Configurar os pré-requisitos do GitLab** (`gitlab-prerequisitos.md`)
   pra o `.gitlab-ci.yml` rodar de verdade
3. **Fase 3**: integração do frontend (Cognito auth, telas de admin de
   plataforma/empresa, `CboService` trocando `fetch('data/cbo.json')` por
   chamada à API, deploy migrando de Cloudflare Pages pra S3+CloudFront)
4. **Fase 4**: produção (`infra/environments/prod/`, branch `homolog`
   separada, blue/green de verdade)

## Nota sobre este repositório GitLab

Este checkout estava desatualizado (parado em ~6 de agosto, antes até do
rename `app/`→`frontend/`). Se você está lendo isto, o código deve ter sido
sincronizado via `git pull` a partir do push feito no repositório GitHub
equivalente — se `backend/`, `infra/modules/`, `.gitlab-ci.yml` não
existirem aqui, o `git pull` ainda não aconteceu; peça pro usuário rodar.
