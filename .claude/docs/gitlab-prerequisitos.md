# Pré-requisitos de GitLab

O que precisa existir no GitLab **antes** de a pipeline (`gitlab-pipeline.md`) funcionar de verdade. Nada disso é código — é configuração manual (ou via Terraform/OpenTofu do provider GitLab, se preferir versionar) feita uma vez por projeto/grupo.

## 1. Migração do repositório

- Repositório atual está no GitHub. Migrar para GitLab preservando histórico: `git remote add gitlab <url>` + `git push gitlab --all` + `git push gitlab --tags`.
- Decidir se o GitHub continua como mirror (leitura) ou é desativado — evita confusão sobre qual é a fonte de verdade. Recomendado: GitLab como único remote ativo, GitHub arquivado/somente-leitura se mantido por histórico.
- Migrar Issues/PRs abertos manualmente se houver algo relevante em andamento (não migra automático).

## 2. Runners

- Definir se usa **runners compartilhados do GitLab.com** (mais simples, custo por minuto de CI) ou **runner próprio** (self-hosted, ex. rodando em uma instância EC2 pequena ou container) — mais controle sobre ambiente de build e sem limite de minutos, mas exige manutenção.
- Recomendação inicial (uso esporádico, sem equipe de infra dedicada): começar com runners compartilhados do GitLab.com. Migrar para runner próprio só se o volume de pipelines ou requisitos de rede (ex.: acesso a recursos privados da AWS via VPC) exigirem.
- Se runner próprio: registrar com tags (`aws`, `deploy`) para que os jobs de deploy só rodem nele, e runners compartilhados cuidem de lint/teste que não precisam de acesso à AWS.

## 3. Ambientes (Environments)

Criar dois ambientes no GitLab (`Deployments > Environments`):

- `homolog` — aponta para a stack AWS de homologação.
- `production` — aponta para a stack AWS de produção, com **proteção obrigatória** (`Settings > CI/CD > Protected Environments`): só roda deploy se disparado por alguém autorizado ou por pipeline na branch protegida.

## 4. Branches protegidas e fluxo (bloqueio de push direto)

Ninguém — inclusive o dono do projeto — deve dar push direto em `main` ou `homolog`. Configurar em `Settings > Repository > Protected branches`:

- `main` → protegida. **Allowed to push: No one** (ou apenas um bot de release, se necessário futuramente). **Allowed to merge: Maintainers**. Dispara pipeline de **produção** (com aprovação manual antes do deploy real — ver `gitlab-pipeline.md`).
- `homolog` (nome fixo, não usar `develop` para evitar ambiguidade com o ambiente) → protegida, mesmas regras de **Allowed to push: No one**. Dispara pipeline de **homologação** automaticamente a cada merge.
- Toda mudança entra exclusivamente via Merge Request de uma branch de feature (`feature/*`, `fix/*`) para `homolog`, e de `homolog` para `main` quando promovida a produção.
- Merge Requests exigem pipeline verde antes de permitir merge (`Settings > Merge requests > Merge checks > Pipelines must succeed`) — isso é o que torna útil a separação MR vs. pós-merge descrita em `gitlab-pipeline.md`: o botão de merge fica bloqueado até `validate`/`test`/`security` passarem no MR.
- Recomendado também: `Settings > Merge requests > Require approval from code owners` ou no mínimo 1 aprovação, mesmo trabalhando solo — força uma revisão própria "a frio" (ou do Claude Code como segundo par de olhos) antes do merge, em vez de aprovar o próprio MR sem revisão.
- **Squash commits** ao mergear (`Settings > Merge requests > Squash commits when merging: Encourage or Require`) mantém o histórico de `main`/`homolog` limpo, um commit por MR.

## 5. Variáveis e segredos (CI/CD Variables)

Configurar em `Settings > CI/CD > Variables`, marcadas como **Protected** (só disponíveis em branches protegidas) e **Masked** (não aparecem em log):

| Variável | Escopo | Descrição |
|---|---|---|
| `AWS_ROLE_ARN_HOMOLOG` | homolog | Role IAM que a pipeline assume via OIDC para homolog |
| `AWS_ROLE_ARN_PROD` | production | Role IAM que a pipeline assume via OIDC para produção |
| `AWS_REGION` | ambos | Região AWS padrão |
| `TF_STATE_BUCKET_HOMOLOG` / `_PROD` | por ambiente | Bucket do state do OpenTofu, um por ambiente |

Nunca commitar chave de acesso AWS estática — usar **OIDC entre GitLab e AWS** (equivalente ao que já existe para GitHub Actions em `infra/bootstrap/`, adaptar o provider de identidade de `token.actions.githubusercontent.com` para o emissor OIDC do GitLab). Isso elimina a necessidade de `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` como segredo de longa duração.

## 6. Aprovação manual para produção

- `Settings > CI/CD > Protected Environments` permitir configurar quem pode aprovar deploy em `production`.
- A pipeline de produção deve ter um job `manual` (gatilho humano) entre "infra/app validados em homolog" e "aplicar em produção" — nunca automático direto para prod.

## 7. Notificações de falha

- Configurar integração de notificação (Slack/e-mail) em `Settings > Integrations` para alertar quando uma pipeline de `production` falhar — especialmente relevante para o fluxo de rollback automático descrito em `gitlab-pipeline.md`.

## Checklist rápido antes de ativar a pipeline de verdade

- [ ] Repositório migrado, GitHub arquivado/somente leitura
- [ ] Runner(s) disponível(is) e com acesso de rede à AWS quando necessário
- [ ] Ambientes `homolog` e `production` criados, `production` protegido
- [ ] Branches `main` e `homolog` protegidas com **Allowed to push: No one** (push direto bloqueado para todos, inclusive o dono)
- [ ] Merge exige pipeline verde (`validate`/`test`/`security` do fluxo de MR)
- [ ] Pelo menos 1 aprovação exigida no MR antes de mergear
- [ ] Squash commits habilitado no merge
- [ ] OIDC GitLab ↔ AWS configurado (roles separadas por ambiente)
- [ ] Variáveis de CI configuradas como Protected + Masked
- [ ] Aprovação manual configurada para deploy em produção
- [ ] Notificação de falha de pipeline configurada

## Ver também

- [gitlab-pipeline.md](gitlab-pipeline.md) — o `.gitlab-ci.yml` e a lógica de estágios que dependem desta configuração.
