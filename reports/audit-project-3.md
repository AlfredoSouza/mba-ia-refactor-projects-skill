# Auditoria — task-manager-api

## Metadados

- Projeto/raiz: `task-manager-api/`, relativo à raiz deste repositório.
- Data: 2026-11-27.
- Snapshot: `6d1ce6248c3e956801010a89d8bdaab48029bf30`. Working tree: documentação e skill adicionadas; fontes originais sem alterações.
- Execução: OpenAI Codex nesta conversa, seguindo explicitamente [refactor-arch](../task-manager-api/.agents/skills/refactor-arch/SKILL.md), fases 1 e 2. Não é transcrição de uma execução CLI independente nem revisão de outro agente.
- Método: leitura estática de fontes/manifests, inventário auxiliar executado e comparação com a análise inicial. Aplicação não executada nesta fase.
- Estado: aguardando revisão humana; fase 3 não iniciada.

## Fase 1 — PROJECT ANALYSIS

```text
PHASE 1: PROJECT ANALYSIS
Project: task-manager-api
Source files: 15
Physical lines: 1158
HTTP contracts: 22
Phase reached: 2 (human review pending)
```

- Stack: Python + Flask 3.0.0, Flask-SQLAlchemy 3.1.1, flask-cors 4.0.0; requirements.txt também declara marshmallow 3.20.1, requests 2.31.0 e python-dotenv 1.0.0. Sem lock de dependências transitivas; SQLAlchemy instalada ainda não medida. Python disponível: 3.12.14.
- Domínio: Gerenciador de tarefas: usuários/papéis, tarefas, categorias, atraso e produtividade.
- Banco: SQLite tasks.db via Flask-SQLAlchemy; três modelos principais. create_all roda ao importar app; seed.py apaga e repopula dados, portanto não foi executado.
- Arquitetura: Separação parcial em models/routes/services/utils; Blueprints concentram validação, regras, SQL e commits; serviço SMTP não é chamado pelas rotas.
- Contagem: [inventário JSON com hashes](evidence/inventory-project-3.json). Linhas físicas incluem vazias; skill, dependências e arquivos não fonte são excluídos. Os 15 arquivos incluem seed.py e três __init__.py vazios.
- Limitação: ausência de baseline dinâmica; nenhum teste de endpoint/boot aprovado ainda. Python/Node disponíveis não provam que dependências da aplicação funcionam.

### Contratos originais a caracterizar e preservar

Inventário estático; HEAD/OPTIONS automáticos não contam. Campos/status/efeitos detalhados serão capturados no original isolado antes da mudança. As exceções de segurança abaixo fazem parte do escopo submetido à aprovação.

| Método | URL | Declaração no snapshot | Fluxo/contrato observado |
| --- | --- | --- | --- |
| GET | `/` | `task-manager-api/app.py:26` | Índice com message/version |
| GET | `/health` | `task-manager-api/app.py:22` | status/timestamp |
| GET | `/tasks` | `task-manager-api/routes/task_routes.py:11` | Lista de tarefas, nomes das relações e overdue |
| GET | `/tasks/<int:task_id>` | `task-manager-api/routes/task_routes.py:65` | Detalhe e overdue; 404 ausente |
| POST | `/tasks` | `task-manager-api/routes/task_routes.py:85` | JSON title/description/status/priority/user_id/category_id/due_date/tags; criação |
| PUT | `/tasks/<int:task_id>` | `task-manager-api/routes/task_routes.py:156` | Atualização parcial |
| DELETE | `/tasks/<int:task_id>` | `task-manager-api/routes/task_routes.py:225` | Exclusão |
| GET | `/tasks/search` | `task-manager-api/routes/task_routes.py:240` | Filtros q/status/priority/user_id; lista |
| GET | `/tasks/stats` | `task-manager-api/routes/task_routes.py:273` | Contagens por status e atraso |
| GET | `/users` | `task-manager-api/routes/user_routes.py:10` | Lista e task_count |
| GET | `/users/<int:user_id>` | `task-manager-api/routes/user_routes.py:27` | Detalhe e tarefas; excluir password |
| POST | `/users` | `task-manager-api/routes/user_routes.py:42` | name/email/password/role; cadastro com restrição de privilégio |
| PUT | `/users/<int:user_id>` | `task-manager-api/routes/user_routes.py:92` | Edição com proteção de role/active |
| DELETE | `/users/<int:user_id>` | `task-manager-api/routes/user_routes.py:134` | Exclui usuário e tarefas (semântica original a preservar) |
| GET | `/users/<int:user_id>/tasks` | `task-manager-api/routes/user_routes.py:153` | Tarefas do usuário com overdue |
| POST | `/login` | `task-manager-api/routes/user_routes.py:185` | email/password; message/user/token |
| GET | `/reports/summary` | `task-manager-api/routes/report_routes.py:12` | overview, status/prioridade, atraso, atividade e produtividade |
| GET | `/reports/user/<int:user_id>` | `task-manager-api/routes/report_routes.py:103` | Relatório de usuário |
| GET | `/categories` | `task-manager-api/routes/report_routes.py:157` | Categorias com contagem de tarefas |
| POST | `/categories` | `task-manager-api/routes/report_routes.py:167` | name/description/color; criação |
| PUT | `/categories/<int:cat_id>` | `task-manager-api/routes/report_routes.py:190` | Atualização |
| DELETE | `/categories/<int:cat_id>` | `task-manager-api/routes/report_routes.py:211` | Exclusão; verificar efeito ORM nos vínculos na baseline |

## Resumo

| CRITICAL | HIGH | MEDIUM | LOW | Total |
| --- | --- | --- | --- | --- |
| 2 | 3 | 6 | 2 | 13 |

## Findings

Confiança alta na localização e descrição estáticas de todos os achados. Impactos dinâmicos, contagens de consultas e correções ainda serão testados; não se afirma exploração executada.

### P3-01 — [CRITICAL] Hash de senha exposto pelo DTO público

- Catálogo: AP-02; playbook: T02.
- Evidência: [task-manager-api/models/user.py:16-24](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/user.py#L16-L24); [task-manager-api/routes/user_routes.py:27-35](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L27-L35); [task-manager-api/routes/user_routes.py:207-211](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L207-L211).
- Descrição: to_dict inclui password e é usado no detalhe e no login, além de cadastro/edição.
- Impacto e alcance: Hashes podem ser obtidos via API; com MD5 a exposição agrava risco de quebra offline.
- Recomendação: Remover password de toda projeção pública e reutilizar serializer seguro.
- Validação planejada (não executada): Inspecionar recursivamente respostas de detalhe/cadastro/edição/login; nenhuma deve conter senha/hash.
- Confiança: alta; inspeção estática.

### P3-02 — [CRITICAL] Token fictício e atribuição de papéis sem autorização

- Catálogo: AP-14; playbook: T14.
- Evidência: [task-manager-api/routes/user_routes.py:49-77](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L49-L77); [task-manager-api/routes/user_routes.py:119-122](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L119-L122); [task-manager-api/routes/user_routes.py:185-211](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L185-L211).
- Descrição: Login retorna fake-jwt-token com ID; rotas não verificam token; role do body pode ser admin.
- Impacto e alcance: Não há fronteira real de identidade/privilégio para dados, alterações e relatórios.
- Recomendação: Token assinado com expiração, guarda de autenticação, política explícita por papel/dono e proibição de autoelevação.
- Validação planejada (não executada): Token adulterado/expirado falha; usuário comum não altera role nem dados de terceiro; acesso autorizado funciona.
- Confiança: alta; inspeção estática.

### P3-03 — [HIGH] Senha baseada em MD5 sem salt

- Catálogo: AP-03; playbook: T03.
- Evidência: [task-manager-api/models/user.py:27-32](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/user.py#L27-L32).
- Descrição: set_password e check_password usam MD5 diretamente.
- Impacto e alcance: Hash rápido e determinístico facilita tentativas offline.
- Recomendação: Hash scrypt do Werkzeug; transição controlada de MD5 por verificação e rehash no login válido, sem criar novos hashes MD5.
- Validação planejada (não executada): Login legado válido migra; incorreto não migra; novos hashes têm salts diferentes e não saem em JSON.
- Confiança: alta; inspeção estática.

### P3-04 — [HIGH] Rotas concentram persistência e regras de negócio

- Catálogo: AP-04; playbook: T04.
- Evidência: [task-manager-api/routes/task_routes.py:85-153](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L85-L153); [task-manager-api/routes/user_routes.py:42-90](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L42-L90); [task-manager-api/routes/report_routes.py:12-101](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L12-L101).
- Descrição: Blueprints validam campos, consultam ORM, calculam métricas, montam DTO e fazem commit.
- Impacto e alcance: Pastas existentes não evitam acoplamento de HTTP, negócio e transação.
- Recomendação: Manter modelos ORM e Blueprints, extrair controllers/services por domínio e serializers compartilhados.
- Validação planejada (não executada): Regras de tarefa/relatório testáveis sem request; transação tem dono claro; nenhuma migração de ORM desnecessária.
- Confiança: alta; inspeção estática.

### P3-05 — [HIGH] Configuração sensível literal e SMTP acoplado

- Catálogo: AP-02; playbook: T02.
- Evidência: [task-manager-api/app.py:11-15](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/app.py#L11-L15); [task-manager-api/app.py:30-34](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/app.py#L30-L34); [task-manager-api/services/notification_service.py:4-20](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/services/notification_service.py#L4-L20).
- Descrição: Chave da app é literal, debug liga no entry point e serviço SMTP embute credenciais/transporte.
- Impacto e alcance: Configuração insegura e import da app cria tabelas. Serviço SMTP não é chamado pelas rotas atuais: não se afirma envio real nem vazamento em produção.
- Recomendação: Factory/config por ambiente; debug false; inicialização explícita; transporte de notificação injetado, fake nos testes.
- Validação planejada (não executada): Criar duas apps em bancos isolados; import não altera banco real; testes não acessam SMTP; segredo ausente gera erro claro quando necessário.
- Confiança: alta; inspeção estática.

### P3-06 — [MEDIUM] N+1 em relatórios e relações

- Catálogo: AP-07; playbook: T07.
- Evidência: [task-manager-api/routes/report_routes.py:53-67](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L53-L67); [task-manager-api/routes/report_routes.py:159-164](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L159-L164); [task-manager-api/routes/user_routes.py:10-24](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L10-L24); [task-manager-api/routes/task_routes.py:41-57](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L41-L57).
- Descrição: Relatório consulta tasks por usuário e contagem por categoria; listagem usa relações/lazy loads.
- Impacto e alcance: Crescimento de queries com entidades. Query.get pode aproveitar identity map: não se assume SELECT em toda chamada.
- Recomendação: Agregações por usuário/categoria e carregamento antecipado de relações.
- Validação planejada (não executada): Instrumentar SQLAlchemy com mais de um usuário/categoria e comparar contagem e DTOs antes/depois.
- Confiança: alta; inspeção estática.

### P3-07 — [MEDIUM] Regra de atraso e representação duplicadas

- Catálogo: AP-08; playbook: T08.
- Evidência: [task-manager-api/routes/task_routes.py:30-39](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L30-L39); [task-manager-api/routes/task_routes.py:71-80](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L71-L80); [task-manager-api/models/task.py:50-60](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/task.py#L50-L60); [task-manager-api/routes/user_routes.py:171-180](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L171-L180).
- Descrição: Mesmo cálculo de overdue aparece em rotas e model; relatórios também o repetem.
- Impacto e alcance: Correção de regra pode produzir resultados divergentes entre endpoints.
- Recomendação: Função de domínio compartilhada com relógio injetado, respeitando campos específicos de cada resposta.
- Validação planejada (não executada): Tarefa vencida/sem prazo/concluída/cancelada apresenta overdue coerente em listagem, detalhe e relatório.
- Confiança: alta; inspeção estática.

### P3-08 — [MEDIUM] Tipos e corpo JSON insuficientemente validados

- Catálogo: AP-09; playbook: T09.
- Evidência: [task-manager-api/routes/task_routes.py:92-114](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L92-L114); [task-manager-api/routes/task_routes.py:260-264](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L260-L264); [task-manager-api/routes/report_routes.py:190-204](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L190-L204).
- Descrição: len/title e comparações de prioridade pressupõem tipo; int(query) não tem tradução; update de categoria usa 'in data' sem validar null.
- Impacto e alcance: Payload malformado pode virar 500 e alterações aceitam formatos inconsistentes.
- Recomendação: Validar JSON objeto, tipos/limites/enum e filtros antes do caso de uso; unificar validação de create/update.
- Validação planejada (não executada): null, arrays, title numérico, prioridade textual e ID malformado produzem 400 sem alteração no banco.
- Confiança: alta; inspeção estática.

### P3-09 — [MEDIUM] Tratamento de erros disperso e bare except

- Catálogo: AP-10; playbook: T10.
- Evidência: [task-manager-api/routes/task_routes.py:62-63](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L62-L63); [task-manager-api/routes/task_routes.py:146-153](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L146-L153); [task-manager-api/routes/user_routes.py:80-90](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L80-L90).
- Descrição: Handlers repetem try/commit/rollback; bare except omite diagnóstico, enquanto outras rotas deixam exceção escapar.
- Impacto e alcance: Cliente e logs têm tratamento inconsistente e manutenção replica lógica de falha.
- Recomendação: Unidade de trabalho com rollback e handlers centrais para erro de validação/domínio/inesperado.
- Validação planejada (não executada): Erro SQL simulado reverte sessão, não expõe detalhes e permite próxima requisição; 404/405 preservados.
- Confiança: alta; inspeção estática.

### P3-10 — [MEDIUM] Query.get é API legacy

- Catálogo: AP-11; playbook: T11.
- Evidência: [task-manager-api/routes/task_routes.py:67](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L67); [task-manager-api/routes/user_routes.py:29](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/user_routes.py#L29); [task-manager-api/routes/report_routes.py:105](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L105).
- Descrição: As rotas usam Query.get; Flask-SQLAlchemy 3.1.1 opera na linha SQLAlchemy 2.x, em que esse método é legacy/deprecated.
- Impacto e alcance: Dívida de compatibilidade; API continua disponível e não é descrita como removida.
- Recomendação: Substituir por db.session.get(Model, id); preferir select/session.execute nas consultas novas.
- Validação planejada (não executada): Entidade existente retorna mesmo DTO público, ausente preserva 404; capturar avisos de depreciação.
- Confiança: alta; inspeção estática.

### P3-11 — [MEDIUM] datetime.utcnow deprecated no runtime disponível

- Catálogo: AP-11; playbook: T11.
- Evidência: [task-manager-api/models/task.py:15-16](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/task.py#L15-L16); [task-manager-api/models/task.py:50-60](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/task.py#L50-L60); [task-manager-api/models/user.py:14](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/models/user.py#L14); [task-manager-api/routes/report_routes.py:35-45](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/report_routes.py#L35-L45).
- Descrição: Uso de utcnow aparece em defaults e regras. Python disponível: 3.12.14; o projeto não fixa versão de Python.
- Impacto e alcance: Depreciação aplicável ao runtime 3.12; troca ingênua por datetime aware quebra comparação com coluna/data naive.
- Recomendação: Centralizar relógio UTC usando datetime.now(UTC), normalizando explicitamente a persistência naive existente até migração de schema.
- Validação planejada (não executada): Comparações com prazo antigo e serialização mantêm contrato; warnings de utcnow desaparecem no Python 3.12.
- Confiança: alta; inspeção estática.

### P3-12 — [LOW] Imports sem uso no entry point

- Catálogo: AP-13; playbook: T13.
- Evidência: [task-manager-api/app.py:7](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/app.py#L7).
- Descrição: os/sys/json são importados, mas não usados no módulo; datetime é usado.
- Impacto e alcance: Ruído dificulta identificar dependências efetivas.
- Recomendação: Remover imports não utilizados sem remover datetime necessário ao health.
- Validação planejada (não executada): Import/boot e GET /health permanecem funcionais.
- Confiança: alta; inspeção estática.

### P3-13 — [LOW] Constantes de validação duplicadas em literais

- Catálogo: AP-13; playbook: T13.
- Evidência: [task-manager-api/routes/task_routes.py:96-114](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/routes/task_routes.py#L96-L114); [task-manager-api/utils/helpers.py:110-116](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api/utils/helpers.py#L110-L116).
- Descrição: Tamanho de título, prioridade e valores padrão são repetidos apesar das constantes existentes.
- Impacto e alcance: Alterar política exige encontrar vários pontos.
- Recomendação: Centralizar constantes e validação preservando valores originais.
- Validação planejada (não executada): Testar títulos nos limites 3/200, prioridade 1/5 e defaults.
- Confiança: alta; inspeção estática.

## APIs deprecated/legacy

P3-10: Query.get é legacy/deprecated na linha SQLAlchemy 2.x; substituir por Session.get mantendo 404. [Documentação SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html#sqlalchemy.orm.Query.get) e [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/en/stable/legacy-query/).

P3-11: datetime.utcnow é deprecated desde Python 3.12, versão disponível nesta sessão; o projeto não declara restrição de runtime. Usar relógio UTC explícito com normalização consistente para a persistência existente. [Documentação Python 3.12](https://docs.python.org/3.12/library/datetime.html#datetime.datetime.utcnow).

## Cobertura da análise inicial

Referência: [análise anterior à skill](../docs/analise-inicial.md).

| ID inicial | Finding da auditoria | Resultado |
| --- | --- | --- |
| M3-01 | P3-03 | Confirmado por leitura do código |
| M3-02 | P3-06 | Confirmado por leitura do código |
| M3-03 | P3-07 | Confirmado por leitura do código |
| M3-04 | P3-12 | Confirmado por leitura do código |
| M3-05 | P3-13 | Confirmado por leitura do código |

## Plano MVC e compatibilidade

### Estrutura proposta
```text
app.py                      # factory e entry point
config.py                   # ambiente
database.py                 # extensão e inicialização explícita
models/                     # entidades ORM preservadas e regras de domínio
routes/                     # Blueprints com fronteira HTTP
controllers/                # tarefas, usuários, categorias, relatórios e login
services/                   # casos de uso, autenticação e consultas agregadas
serializers/                # projeções públicas sem hashes
validators/                 # tipos e constantes
errors.py                   # tradução HTTP
tests/                      # contratos, permissões e regressões
```

### Compatibilidade submetida à revisão
Preservar os 22 pares método/URL, os campos de tarefa/categoria, as métricas e o formato de datas vigente. A semântica de excluir usuário com suas tarefas permanece, sujeita a permissão administrativa.

- Remover password do JSON; substituir token fictício por token assinado com expiração. Login continua retornando message/user/token.
- Índice/health/login e cadastro de usuário comum ficam públicos. Demais recursos exigem autenticação.
- Usuário comum acessa/edita o próprio perfil e tarefas próprias; listagens/buscas são filtradas por dono. Não altera role/active nem atribui tarefa a terceiro.
- Administrador gerencia usuários/papéis e exclusões. Manager e admin consultam relatórios gerais e gerenciam categorias; demais usuários leem categorias e consultam seu próprio relatório. Manager não promove usuários nem obtém direitos de admin.
- Cadastro público só aceita role user; tentativas de elevar privilégio são rejeitadas. Administrador inicial criado por comando didático explícito, nunca senha padrão de produção.
- Verificar MD5 apenas para transição de registros legados em login válido, substituindo imediatamente por scrypt; novos cadastros usam scrypt.
- Validar tipos e unificar erros. Centralizar relógio sem misturar naive/aware nem alterar arbitrariamente datas existentes.

### Validação prevista
Baseline do original em cópia isolada, sem executar seed sobre banco do usuário. Boot em loopback e cobertura dos 22 contratos, com credenciais de teste e permissões aplicáveis; CRUD de tarefa/usuário/categoria, relatórios, buscas e stats. Casos de prazo, lista vazia, inexistentes, inválidos, login MD5 migrado e token adulterado/expirado. Medir queries com datasets múltiplos, falha SQL/rollback e remoção de hashes. Nenhum email real será enviado; notificações usam fake.

## Gate de aprovação

Fases 1/2 concluídas. Fase 3 não iniciada. Decisão humana: **pendente**.

A skill exige: “Pause após apresentar o relatório e peça confirmação explícita antes de iniciar a Fase 3.” A pergunta será apresentada no chat junto aos três relatórios. Aprovação deve abranger estrutura, correções de segurança e exceções de contrato acima. Registro de validação pós-refatoração será separado para preservar estas evidências do snapshot original.

## Atualização posterior ao snapshot

A fase 3 foi autorizada pelo aluno e executada. Consulte o [registro de aprovação](approval.md) e os [resultados da refatoração](refactoring-results.md). O estado pendente descrito acima pertence ao instante da auditoria original.
