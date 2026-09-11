# Código Limpo & Tamanho de Arquivos

Regras práticas para manter o código navegável — tanto para humanos quanto para o Claude Code trabalhar com contexto pequeno e preciso.

## Limite de tamanho por arquivo

- **250 linhas de código é o teto de conforto**, não um limite rígido. Passar um pouco não é erro automático.
- Ao ultrapassar 250 linhas, pare e pergunte: *este arquivo tem mais de uma responsabilidade?* Se sim, fragmente. Se é uma única responsabilidade coesa que só é grande (ex.: uma tabela de mapeamento extensa, um schema de validação com muitos campos), manter é aceitável.
- Nunca fragmente só para "ficar abaixo do número" — isso cria acoplamento artificial entre arquivos que deveriam ser um só (import excessivo, estado espalhado). Fragmentação motivada por linha de comando, não por coesão, é pior que o arquivo grande.
- Testes são exceção parcial: um arquivo de teste que cobre bem um módulo pode passar de 250 linhas por ter muitos casos — divida por comportamento testado, não por contagem.

## Sinais de que um arquivo deveria ser fragmentado

- Mistura camadas (ex.: lógica de negócio + acesso a banco + validação de entrada no mesmo arquivo).
- Tem duas ou mais razões para mudar (regra de negócio muda por um motivo, formato de resposta HTTP muda por outro).
- Contém múltiplas classes/funções exportadas que não compartilham estado ou propósito direto.
- O nome do arquivo já não descreve mais o que ele faz sem usar "e" ou "utils" genérico.

## Backend (Python + FastAPI)

- Um serviço por arquivo (`service.py` por módulo), nome descreve a responsabilidade — evitar um `services.py` genérico agregando várias classes sem relação.
- Funções puras de cálculo/validação separadas de efeitos colaterais (I/O, banco via Data API, chamadas HTTP) — facilita teste unitário sem mock pesado.
- Schemas Pydantic (`schemas.py`) e modelos de tabela (`models.py`) vivem dentro do módulo de domínio a que pertencem (`modules/empresas/schemas.py`), nunca em um `schemas.py`/`models.py` global na raiz do projeto.
- `router.py` só orquestra (valida entrada via schema, chama `service`, formata resposta) — regra de negócio fica em `service.py`, nunca no handler do endpoint.
- Evite `__init__.py` que reexporta tudo de um módulo escondendo de onde algo vem — import explícito do submódulo (`from app.modules.empresas.service import CriarEmpresa`).

## Frontend (Angular)

- Um componente, uma responsabilidade de UI. Se um componente cresce por ter lógica de negócio embutida, extraia para um `service`.
- Templates grandes (`.html`) que passam de ~150 linhas geralmente indicam que o componente deveria virar dois (ex.: separar um formulário complexo em subcomponentes).
- Lógica de cálculo pura nunca vive dentro de um componente — sempre em `core/` como serviço testável isoladamente (é o padrão que o projeto já segue com `CalculoService`, `CboService` etc. — manter).

## Nomenclatura e clareza

- Nomes de função/variável descrevem o quê, não o como. Comentário só quando o *porquê* não é óbvio pelo código (decisão não trivial, workaround de bug, regra legal específica como o CLT art. 429).
- Evite abreviações não óbvias. `calc`, `qtd`, `tmp` como nome de variável de vida curta são aceitáveis; como nome de função pública, não.
- Português é aceitável para termos de domínio (já é o padrão do projeto: `Aprendiz`, `CboService`, `avaliarSituacao`) — manter consistência com o que já existe em vez de misturar idiomas na mesma camada.

## Duplicação e abstração

- Três repetições da mesma lógica é o gatilho para extrair, não duas. Duas ocorrências parecidas geralmente ainda não sabem se são "a mesma regra" ou coincidência.
- Não abstrair para casos hipotéticos futuros ("pode ser que outro cliente precise disso depois"). Resolver o problema que existe agora.
- Preferir composição (funções pequenas combinadas) a herança profunda, especialmente em serviços de regra de negócio onde múltiplas variações (CLT, aprendiz afastado, terceirizado etc.) tendem a mudar independentemente.

## Ver também

- [estrutura-pastas.md](estrutura-pastas.md) — organização de diretórios que complementa estas regras de tamanho/coesão.
