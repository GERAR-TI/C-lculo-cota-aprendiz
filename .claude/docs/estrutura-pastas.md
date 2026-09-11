# Organização de Pastas

Princípio central: **organizar por função/domínio, nunca por tipo técnico solto**. Uma pasta `utils/` ou `misc/` genérica virando depósito de tudo é o sintoma que este documento existe para evitar.

## Regra geral

- Cada pasta representa uma responsabilidade clara. Se ao abrir uma pasta você não consegue descrever o que ela faz em uma frase, ela está misturando categorias.
- Arquivos "soltos" (sem pasta própria) numa pasta compartilhada só são aceitáveis quando são poucos (2-3) e realmente não têm relação entre si nem crescimento esperado. Ao crescer, criar subpasta.
- Nome de pasta no plural quando agrupa instâncias do mesmo tipo (`services/`, `components/`, `modelos/`); no singular quando é um módulo/domínio (`calculo/`, `auth/`).

## Frontend (Angular) — já em uso, manter e estender

```
frontend/src/app/
  core/                    # serviços de domínio, sem UI
    calculo/
    cbo/
    export/
    import/
    ajuda/
    theme/
    modelos/               # tipos e interfaces de domínio
  features/                # uma pasta por tela/fluxo
    entrada/
    resultado/
    ajuda/
  shared/                  # (a criar quando surgir 2º consumidor) componentes/pipes reutilizados entre features
```

Regra ao adicionar uma feature nova: cria-se `features/<nome>/` com seu componente, template, estilo e spec juntos — não espalhar template e lógica em pastas diferentes.

## Backend (novo, Python + FastAPI) — estrutura recomendada

```
backend/
  app/
    modules/                # um domínio de negócio por subpasta
      auth/
        router.py
        service.py
        schemas.py
      empresas/              # empresas, planos, assinaturas, licenças
        router.py
        service.py
        schemas.py
        models.py
      usuarios/
      cbo/                   # base de CBO, CRUD manual pelo admin da plataforma
      auditoria/
      faturamento/            # eventos de uso, agregação para cobrança per_usage
    shared/
      middlewares/            # ex.: tenant_context.py (isolamento multi-tenant)
      security/                # extração/validação de claims do token
      errors/
    config/                   # leitura de env vars, configuração de conexão (settings.py, database.py)
    db/
      migrations/              # Alembic
    main.py                    # cria app FastAPI, inclui routers
    handler.py                 # entrypoint Lambda (Mangum(app))
  worker/                      # Lambda separada, consumidora de fila (SQS)
    handler.py
    processadores/
  tests/
    unit/
    integration/
```

- **Nunca** criar uma pasta `routers/`, `services/`, `schemas/` no nível raiz agrupando de todos os domínios juntos — isso é organizar por tipo técnico, exatamente o padrão a evitar. Agrupar por módulo de negócio (`modules/auth/`, `modules/empresas/`) e, dentro de cada módulo, os arquivos técnicos ficam juntos por coesão.
- `shared/` só recebe algo que é genuinamente usado por 2+ módulos. Um único uso não justifica sair do módulo.
- O backend é multi-tenant (schema único, isolamento por `tenant_id` via Row-Level Security no Postgres) — todo acesso a dado de tenant passa pelo middleware em `shared/middlewares/tenant_context.py`, nunca decisão ad-hoc dentro de um router/service individual.

## Infraestrutura (OpenTofu)

```
infra/
  bootstrap/            # já existe — setup inicial (OIDC, state bucket)
  cloudflare.tf          # já existe — DNS (aponta para o CloudFront) e validação do certificado ACM
  modules/               # blocos reutilizáveis
    lambda-backend/       # Lambda FastAPI (Mangum), API síncrona
    lambda-worker/         # Lambda consumidora de fila SQS (email, auditoria assíncrona)
    aurora/                 # Aurora Serverless v2 + Data API, sem VPC pública exposta
    cognito/                # User Pool, App Client, custom attributes (tenant_id, role)
    sqs/                     # fila + DLQ
    api-gateway/              # HTTP API + JWT authorizer (Cognito) + CORS
    frontend-hosting/          # S3 + CloudFront + certificado ACM
  environments/           # configuração específica por ambiente
    homolog/
    prod/
```

- Separar **módulos reutilizáveis** (definição genérica de "como provisionar uma Lambda") de **configuração por ambiente** (quais valores/tamanhos usar em homolog vs. prod). Evita duplicar `.tf`/`.tofu` inteiro por ambiente.
- Não existe mais Lambda/EventBridge de scraping de CBO — a base é editada manualmente pelo admin da plataforma via `backend/app/modules/cbo/`, sem job automático.

## Scraper (Python) — já enxuto, manter como está

Arquivo único (`scraper.py`) é aceitável hoje pelo tamanho e coesão do que faz. Se crescer para múltiplas responsabilidades (ex.: adicionar uma segunda fonte de dados além do MTE), fragmentar por fonte/etapa nesse momento, não antes.

## Checklist ao criar algo novo

1. Este arquivo pertence a um domínio existente? → vai na subpasta desse domínio.
2. É um domínio novo? → cria subpasta própria, não solta na raiz de `core/`, `modules/` etc.
3. Vou usar isso em 2+ lugares diferentes agora (não "talvez depois")? → `shared/`.
4. Ainda não sei onde encaixar → é sinal de que a responsabilidade não está clara; resolver isso antes de escrever o código, não depois.

## Ver também

- [codigo-limpo.md](codigo-limpo.md) — regras de tamanho e coesão dentro de cada arquivo.
