# Pipeline GitLab CI/CD

Referência de como a pipeline deve ser estruturada quando implementada. Pressupõe os pré-requisitos em [gitlab-prerequisitos.md](gitlab-prerequisitos.md) já configurados.

## Estado atual da implementação (`.gitlab-ci.yml`)

O `.gitlab-ci.yml` na raiz do repo já implementa a estrutura abaixo, mas com duas simplificações conscientes em relação ao desenho completo deste documento, dado que a infra do SaaS ainda está em construção (só existe `infra/environments/homolog`):

- **Só existe a branch `main` e o ambiente `homolog` por enquanto** — não há branch `homolog` separada nem ambiente `production`. Todo o fluxo de deploy roda a partir de `main`, contra o único ambiente que existe hoje. Quando `infra/environments/prod` for criado (Fase 4 do plano de SaaS), a pipeline precisa ganhar a segunda branch/ambiente descrita neste doc.
- **`apply-infra` é manual mesmo em homolog** (não só em produção como a tabela "Homolog vs. Produção" abaixo descreve) — desvio deliberado enquanto a infra é nova e ainda não passou por um ciclo real de apply/destroy. Reavaliar quando a infra estiver mais madura.
- **`switch-traffic`/`cleanup-old-infra` são placeholders.** A troca blue/green descrita neste doc não está implementada nos módulos OpenTofu (`infra/modules/`) — `apply-infra` hoje sempre aplica in-place. Quando `plan-infra` detecta `# forces replacement`, esses estágios avisam e pedem intervenção manual em vez de fingir orquestrar a troca.
- **`integration-test` faz uma checagem mínima** (conectividade via RDS Data API, `SELECT 1`) — a suíte completa de isolamento por RLS (`backend/tests/integration/test_rls_isolamento.py`) ainda roda só localmente contra Postgres via psycopg, não foi portada para rodar em CI contra Data API.

## Princípios

1. **Dois ambientes, duas pipelines de deploy**: `homolog` (automática a cada merge na branch `homolog`) e `production` (na `main`, com aprovação manual antes de aplicar).
2. **Estágios em ordem lógica, nunca tudo em paralelo de largada.** Cada estágio só começa se o anterior passou — falha rápida economiza tempo de runner e evita, por exemplo, rodar teste de carga contra infraestrutura que nem validou lint.
3. **Detectar o que mudou** (infra vs. aplicação) e decidir o que rodar — não reaplicar infraestrutura que não mudou só porque um commit tocou apenas o frontend.
4. **Infra sempre antes de aplicação.** A aplicação depende da infra existir e estar íntegra; nunca o contrário.
5. **Nunca destruir antes de substituir.** Ao trocar algo em infra (ex.: redimensionar um recurso que exige recriação), o recurso novo sobe primeiro, a aplicação é validada rodando nele, e só então o recurso antigo é destruído.
6. **Qualquer falha em um estágio de aplicação para a pipeline e aciona rollback** do que já foi aplicado naquela execução — nunca deixar o ambiente em estado parcialmente atualizado.
7. **Nada de deploy roda em Merge Request.** MR dispara só a parte de validação (rápida); deploy real só acontece no pipeline pós-merge, na branch protegida. Ver seção "MR vs. merge efetivo" abaixo.

## MR vs. merge efetivo: o que roda em cada momento

Ninguém faz push direto em `main` nem em `homolog` — ambas são branches protegidas (ver checklist em [gitlab-prerequisitos.md](gitlab-prerequisitos.md)). Todo código chega lá via Merge Request, e a pipeline se divide em dois momentos com propósitos diferentes:

**Ao abrir/atualizar um MR** (`rules: if: $CI_PIPELINE_SOURCE == "merge_request_event"`) — feedback rápido para quem está revisando, sem tocar em nenhum ambiente real:

```
validate  → test  → security
```

Só isso. Sem `detect`, sem infra, sem deploy — um MR nunca aplica nada em homolog ou produção, mesmo que toque em `infra/**`. O objetivo é responder rápido ("este código está limpo, passa nos testes, não introduz vulnerabilidade óbvia") para o autor e o revisor, e ser o gate que bloqueia o botão de merge (`Settings > Merge requests > Pipelines must succeed`, já coberto nos pré-requisitos).

**Após o merge efetivo na branch protegida** (`rules: if: $CI_PIPELINE_SOURCE == "push"` combinado com `$CI_COMMIT_BRANCH == "homolog"` ou `"main"`) — pipeline completa, incluindo deploy:

```
validate → test → security → detect → plan-infra → apply-infra →
integration-test → deploy-app → smoke-test → switch-traffic → cleanup-old-infra
```

`validate`/`test`/`security` rodam de novo aqui (não dá para "herdar" o resultado do pipeline do MR com segurança — outro commit pode ter entrado na branch entre a aprovação do MR e o merge), mas como já rodaram no MR, raramente pegam algo novo — o ganho de rodar em ambos os momentos é justamente pegar esse "algo mudou depois da aprovação".

Motivo de nunca rodar `apply-infra`/`deploy-app` em pipeline de MR: mudanças de infra e deploy só devem acontecer contra código já revisado e mergeado — rodar deploy a partir de um branch de MR (que pode ainda mudar, ter commits squashados, ou nunca ser mergeado) quebraria a garantia de que "o que está em produção é exatamente o que está em `main`".

## Ordem dos estágios (pipeline pós-merge, completa)

```
1. validate     → lint, formatação, type-check (rápido, falha barata)
2. test         → testes unitários (backend + frontend)
3. security     → SAST, dependency scanning, secret detection
4. detect       → compara mudanças: infra/** vs frontend/**|backend/** desde o último deploy bem-sucedido
5. plan-infra    → (se infra mudou) terraform/tofu plan, output revisável
6. apply-infra   → (se infra mudou) aplica infra NOVA ao lado da antiga (blue/green)
7. integration-test → testes de integração contra a infra recém-aplicada (ainda não é a "oficial")
8. deploy-app    → build e deploy do frontend/backend apontando para a infra nova
9. smoke-test    → validação pós-deploy: endpoints respondem, health checks OK
10. switch-traffic → promove a infra nova a "oficial" (troca de DNS/alias/roteamento)
11. cleanup-old-infra → destrói a infra antiga, só após switch-traffic confirmado
```

Se qualquer estágio de 5 a 10 falhar → aciona `rollback` (ver seção própria) em vez de seguir para o próximo. `cleanup-old-infra` só roda depois de `switch-traffic` ter sucesso — é a garantia de que nunca se destrói o antigo sem o novo já assumido.

## Estágio 1-2: validate + test

Rodar separado para backend e frontend (jobs paralelos **dentro** do mesmo estágio são aceitáveis — a ordem sequencial importa entre estágios, não necessariamente dentro de um estágio quando os itens são independentes):

- `validate`: ESLint + Prettier (backend e frontend), `tsc --noEmit` para checagem de tipos.
- `test`: testes unitários (Vitest no frontend, conforme já configurado; Jest ou Vitest no backend novo). Cobertura mínima a definir quando o backend existir — não travar a pipeline por cobertura no início, mas medir e reportar.

## Estágio 3: security

Em ordem (mais rápido/barato primeiro):

1. **Secret detection** — escaneia o diff em busca de credenciais commitadas (ex. `gitleaks` ou o Secret Detection nativo do GitLab Ultimate/scanner open-source equivalente). Deve ser o primeiro item de segurança: se há um segredo vazado, nada mais importa até resolver isso.
2. **Dependency scanning** — vulnerabilidades conhecidas em pacotes npm (`npm audit` ou GitLab Dependency Scanning).
3. **SAST** (Static Application Security Testing) — análise estática do código backend/frontend em busca de padrões inseguros (injeção, XSS, etc.) — relevante especialmente para os endpoints de autenticação e auditoria.

Falha em `security` bloqueia a pipeline sempre em produção. Em homolog, pode-se optar por não bloquear (permitir seguir com warning) para não travar iteração — a decidir quando a pipeline for implementada; produção nunca é permissiva aqui.

## Estágio 4: detect (infra vs. aplicação)

Job que compara os arquivos alterados desde o último commit deployado com sucesso naquele ambiente:

- Mudança em `infra/**` → seta uma variável/artefato indicando "infra mudou", aciona estágios 5-6.
- Mudança em `frontend/**`, `backend/**` → seta "app mudou", aciona estágio 8 diretamente (pulando 5-6-7 se infra não mudou).
- Se nada relevante mudou (ex.: só `docs/`) → pipeline encerra cedo, sem deploy.

## Estágio 5-6: plan-infra + apply-infra (blue/green)

- `plan-infra`: `tofu plan`, salva o plano como artefato. Em produção, o plano fica visível para quem for aprovar o deploy manual.
- `apply-infra`: aplica a infraestrutura **nova em paralelo à antiga** quando a mudança exige recriação (ex.: nova versão de Lambda com config incompatível, novo cluster Aurora). Para mudanças que o próprio provedor já atualiza in-place com segurança (ex.: variável de ambiente de uma Lambda existente), não há necessidade de duplicar recurso — blue/green vale para mudanças estruturais, não para todo `apply`.
- Regra prática: se o `tofu plan` mostra `# forces replacement` em um recurso crítico (banco, função que serve tráfego), esse é o sinal de que o fluxo blue/green se aplica; para mudanças in-place, `apply-infra` direto é aceitável e mais simples.

## Estágio 7: integration-test

Testes de integração rodando contra a infraestrutura recém-aplicada (a "nova", ainda não recebendo tráfego real se for um cenário blue/green). Valida que a infra está funcionalmente correta antes de a aplicação ser implantada nela.

## Estágio 8-9: deploy-app + smoke-test

- `deploy-app`: build do frontend (Angular) e/ou pacote do backend (Lambda), aponta para a infra da vez (nova, se houve blue/green; existente, se não houve mudança estrutural).
- `smoke-test`: checagem mínima pós-deploy — endpoints de health check respondem, login funciona, cálculo básico retorna resultado esperado. Não é a suíte completa de testes, é a validação de "não está quebrado" antes de assumir tráfego real.

## Estágio 10: switch-traffic

Só existe quando houve blue/green (infra nova). Promove a infra nova a oficial — troca de alias/DNS/roteamento (ex.: alias da Lambda, endpoint do Aurora, distribuição CloudFront apontando para o S3/origem nova). Esse é o ponto de não-retorno controlado: depois daqui, a infra antiga não recebe mais tráfego novo, mas ainda existe (não foi destruída) até o próximo estágio confirmar.

## Estágio 11: cleanup-old-infra

Destrói a infraestrutura antiga **somente** após `switch-traffic` ter sido bem-sucedido e, em produção, após um intervalo de observação (a definir — ex.: manter recurso antigo disponível por N horas/dias antes de destruir, permitindo rollback manual rápido se um problema aparecer só sob carga real que o smoke-test não capturou).

## Rollback

Acionado automaticamente se qualquer estágio de 5 a 10 falhar:

- **Falha em `apply-infra` ou `integration-test`**: a infra nova nunca chegou a receber tráfego — basta destruir os recursos novos que já tenham sido criados parcialmente (`tofu destroy` restrito ao que essa execução criou) e manter a infra antiga intacta, que nunca foi tocada. Pipeline termina em falha, nenhuma ação manual necessária.
- **Falha em `deploy-app` ou `smoke-test`**: mesma lógica — a infra "oficial" continua sendo a antiga (switch-traffic nunca aconteceu), então não há rollback de tráfego a fazer, só limpeza dos recursos novos que não passaram na validação.
- **Falha após `switch-traffic`** (situação mais delicada — ex.: `cleanup-old-infra` falha no meio, ou um problema só aparece depois da troca): reverter o switch-traffic apontando de volta para a infra antiga (que ainda existe, pois só é destruída no último estágio) e cancelar o `cleanup-old-infra`. Isso é o motivo pelo qual a infra antiga só é destruída por último — ela é a rede de segurança do rollback.
- Toda execução de rollback deve gerar log claro do que foi revertido e notificar (ver `gitlab-prerequisitos.md`, item 7).

## Diferenças homolog vs. produção (pipeline pós-merge)

| Aspecto | Homolog | Produção |
|---|---|---|
| Gatilho | Automático a cada merge na branch `homolog` | Automático até `plan-infra`/`test`; aplicação exige aprovação manual |
| Bloqueio por `security` | Pode seguir com warning (a decidir) | Sempre bloqueia |
| Intervalo antes de `cleanup-old-infra` | Curto ou imediato | Intervalo de observação maior |
| Aprovação manual | Não | Sim, antes de `apply-infra`/`deploy-app` em produção |

## Ver também

- [gitlab-prerequisitos.md](gitlab-prerequisitos.md) — configuração de GitLab necessária para esta pipeline funcionar, incluindo proteção das branches `main`/`homolog` que torna o fluxo MR-only obrigatório.
- [estrutura-pastas.md](estrutura-pastas.md) — organização de `infra/` que a detecção de mudanças (estágio 4) pressupõe.
