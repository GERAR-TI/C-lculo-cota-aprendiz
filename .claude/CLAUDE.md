## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships. graphify-out/ is NOT versioned (it's generated locally, gitignored on purpose — see .gitignore) — every fresh checkout starts without it.

Rules:
- If graphify-out/graph.json does not exist (fresh checkout, or after cloning this repo elsewhere, e.g. a GitLab mirror), run `graphify update .` once to generate it before doing anything else that needs it (AST-only, no API cost).
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

## Guias de desenvolvimento

Antes de escrever ou revisar código, infraestrutura ou pipeline neste projeto, consultar os guias abaixo — eles são a fonte de verdade para convenções deste repositório e têm precedência sobre preferências genéricas:

- **[docs/codigo-limpo.md](docs/codigo-limpo.md)** — limite de ~250 linhas por arquivo (teto de conforto, não regra rígida — avaliar fragmentação por coesão, não por contagem), convenções de nomenclatura, quando extrair abstrações.
- **[docs/estrutura-pastas.md](docs/estrutura-pastas.md)** — organização por domínio/função, nunca por tipo técnico solto numa pasta só. Consultar antes de criar qualquer arquivo novo para saber onde ele pertence.
- **[docs/gitlab-pipeline.md](docs/gitlab-pipeline.md)** — ordem dos estágios de CI/CD, separação infra-antes-de-app, estratégia blue/green e rollback automático. Consultar ao criar ou alterar `.gitlab-ci.yml`.
- **[docs/gitlab-prerequisitos.md](docs/gitlab-prerequisitos.md)** — configuração de GitLab (ambientes, OIDC, variáveis protegidas) que a pipeline pressupõe.

Projeto está migrando de GitHub Actions para GitLab CI/CD (dois ambientes: homolog e produção) — ver os dois documentos acima antes de tocar em qualquer arquivo de pipeline ou infraestrutura.
