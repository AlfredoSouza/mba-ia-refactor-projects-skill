# Resultado da refatoração e validação

Data: 2026-11-27. [Aprovação humana](approval.md): o aluno respondeu “seguir” após receber os três planos. As auditorias originais foram preservadas; este documento registra a fase 3.

## Resultado medido

| Projeto | Fontes antes → depois | Linhas físicas antes → depois | Contratos HTTP | Testes de regressão |
| --- | --- | --- | --- | --- |
| E-commerce | 4 → 23 | 780 → 797 | 19/19 | 8/8 |
| LMS | 3 → 15 | 180 → 393 | 3/3 | 8/8 |
| Task Manager | 15 → 31 | 1158 → 1138 | 22/22 | 9/9 |

Contagens posteriores incluem testes próprios; excluem dependências, skill e artefatos. Não são métricas de cobertura de linhas. [Resumo estruturado](evidence/validation-summary.json) registra **44 contratos HTTP** e **25 testes de regressão**, todos aprovados.

As aplicações foram iniciadas em servidores reais de loopback com porta livre, bancos temporários ou em memória e dados sintéticos. Os scripts encerram os servidores e fecham os bancos. Nenhum gateway ou SMTP real foi chamado.

### Baseline e comparação

O original é extraído do commit `6d1ce6248c3e956801010a89d8bdaab48029bf30` em diretório temporário. Cada execução usa processos/ambientes independentes, as mesmas dependências resolvidas e dados determinísticos. A comparação cobre status, campos e valores das respostas selecionadas, além de efeitos no banco.

Datas de execução são normalizadas e os campos cuja remoção foi aprovada (senha/hash, segredo, caminho interno, debug e token) são retirados da comparação. Preservar o valor de um token não é requisito. Não se remove arbitrariamente outro campo para fazer a comparação passar.

Duas operações têm comparação específica: /admin/query passou a aceitar apenas counts, e DELETE de usuário no LMS corrige o texto de sucesso e proíbe exclusão com vínculo. As respectivas permissões, resposta permitida e efeito no banco são testados separadamente. Nenhum 404 acidental foi contado como sucesso de endpoint.

### Logs reais

| Projeto | Original | Refatorado HTTP | Regressões |
| --- | --- | --- | --- |
| E-commerce | [baseline](evidence/baseline-project-1.log) | [HTTP](evidence/http-project-1.log) | [8 testes](evidence/regressions-project-1.log) |
| LMS | [baseline](evidence/baseline-project-2.log) | [HTTP](evidence/http-project-2.log) | [8 testes](evidence/regressions-project-2.log) |
| Task Manager | [baseline](evidence/baseline-project-3.log) | [HTTP](evidence/http-project-3.log) | [9 testes](evidence/regressions-project-3.log) |

Os logs de regressão incluem erros sintéticos esperados para provar rollback, seguidos de testes aprovados; não são falhas de boot. JSONs baseline/refactored e inventários com SHA-256 também estão em evidence/.

## Estruturas antes e depois

```text
E-commerce
antes: app.py, controllers.py, models.py, database.py
depois:
  app.py / config.py / errors.py / database.py / policies.py / seed.py
  routes/ -> controllers/ -> services/ -> models/
  validators/ ; tests/

LMS
antes: src/app.js, src/AppManager.js, src/utils.js
depois:
  src/app.js / server.js / config/ / database/
  src/routes/ -> controllers/ -> services/ -> models/
  src/adapters/ ; middlewares/ ; test/

Task Manager
antes: app.py, database.py, models/, routes/, services/, utils/
depois:
  app.py / config.py / database.py / errors.py / domain.py / seed.py
  routes/ -> controllers/ -> services/ -> models/ (ORM preservado)
  serializers/ ; validators/ ; tests/
```

View, nestas APIs, corresponde à fronteira de roteamento e representação JSON. Não foram criadas telas artificiais. Modelos/repositories não recebem request/response; SQL saiu dos controllers. Serviços coordenam unidades de trabalho e regras de domínio. O seed destrutivo do Task Manager foi substituído por seed explícito que exige banco vazio.

## Reavaliação dos 37 achados

**36 corrigidos no código; 1 parcialmente resolvido por transição legada aprovada.** Não se afirma “zero anti-patterns” nem segurança de produção certificada.

Caminhos abaixo são relativos a cada projeto. Testes se encontram em `tests/test_regressions.py` (Python) e `test/regressions.test.cjs` (Node). As evidências antes da mudança permanecem nos relatórios de auditoria.

| Finding | Estado | Implementação | Evidência/validação |
| --- | --- | --- | --- |
| P1-01 | Corrigido | `models/products.py`; `models/users.py` | SQL parametrizada; teste sql_injection_and_secret_projection |
| P1-02 | Corrigido | `models/users.py`; `controllers/admin.py`; `config.py` | Projeções públicas e teste de ausência de senha/chave/caminho |
| P1-03 | Corrigido | `routes/__init__.py`; `controllers/admin.py` | Token administrativo, flags e allowlist; teste admin_authorization_and_allowlist |
| P1-04 | Corrigido | `services/users.py`; `seed.py` | scrypt e comando explícito de migração; teste salted_passwords_and_explicit_migration |
| P1-05 | Corrigido | `database.py` | Conexão por contexto e teardown; testes app_isolation e concurrent_stock |
| P1-06 | Corrigido | `services/orders.py`; `models/orders.py` | Quantidade positiva/agregação/CAS/rollback; testes de concorrência e falha no segundo item |
| P1-07 | Corrigido | `controllers/`; `models/`; `services/`; `routes/` | Responsabilidades separadas por domínio; comparação dos 19 contratos |
| P1-08 | Corrigido | `models/orders.py` | Uma consulta com JOIN; contagem constante com dez pedidos |
| P1-09 | Corrigido | `validators/__init__.py`; `controllers/products.py` | Validador compartilhado; teste invalid_types_and_shared_product_validation |
| P1-10 | Corrigido | `errors.py` | Erro central sem diagnóstico sensível; teste de falha SQL e recuperação |
| P1-11 | Corrigido | `policies.py`; `services/reports.py` | Faixas nomeadas; limites 1000/5000/10000 testados |
| P1-12 | Corrigido | `controllers/products.py`; `routes/__init__.py` | IDs com nome de domínio; binding validado em HTTP |
| P2-01 | Corrigido | `src/services/checkout.js`; `src/config/settings.js` | Logger recebe evento/ID; teste logs exclude payment and password fields |
| P2-02 | Corrigido | `src/app.js`; `src/routes/`; `src/controllers/`; `src/services/`; `src/models/` | App factory e composição MVC; boot aguarda DB |
| P2-03 | Corrigido | `src/adapters/passwords.js`; `src/database/index.js` | scrypt com salt; senha obrigatória; teste salted password |
| P2-04 | Corrigido | `src/database/index.js`; `src/services/checkout.js` | Unidade completa serializada; falhas em payments/audit_logs revertem todas as escritas |
| P2-05 | Corrigido | `src/middlewares/auth.js`; `src/services/checkout.js` | Token administrativo e prova de senha para email existente |
| P2-06 | Corrigido | `src/services/users.js`; `src/database/index.js` | FKs/restrição 409 para usuário vinculado; efeito de exclusão verificado |
| P2-07 | Corrigido | `src/app.js`; `src/services/checkout.js` | Cache sem consumidor removido; teste de isolamento entre apps |
| P2-08 | Corrigido | `src/models/repositories.js`; `src/services/financial.js` | Uma consulta independentemente de matrículas; totais comparados |
| P2-09 | Corrigido | `src/services/checkout.js` | Tipos/identificador/senha/cartão validados antes de persistência |
| P2-10 | Corrigido | `src/middlewares/errors.js`; `src/database/index.js` | Promessas propagam falha; teste DB errors are centralized |
| P2-11 | Corrigido | `src/services/checkout.js` | Nomes internos de domínio; campos usr/eml/pwd/c_id/card preservados |
| P2-12 | Corrigido | `src/services/financial.js` | totalRevenue sem uso removido; relatório deriva pagamentos |
| P3-01 | Corrigido | `serializers/__init__.py`; `models/user.py` | Sem password em JSON; teste md5_transition_and_no_hash_in_responses |
| P3-02 | Corrigido | `services/auth.py`; `routes/security.py`; `services/users.py` | Token assinado/expirável, leitura de papel no DB e controle por dono |
| P3-03 | Parcial — transição legada | `models/user.py`; `services/auth.py` | Novas senhas usam scrypt; MD5 existente só é verificado para upgrade após login válido |
| P3-04 | Corrigido | `routes/`; `controllers/`; `services/`; `serializers/` | Blueprints finos, controllers e serviços por domínio; 22 contratos comparados |
| P3-05 | Corrigido | `config.py`; `app.py`; `services/notification_service.py` | Segredo por ambiente, debug off, import sem create_all; transporte injetado/fake |
| P3-06 | Corrigido | `services/reports.py`; `services/users.py`; `services/categories.py`; `services/tasks.py` | Queries constantes com dataset ampliado: 2 listagens / 4 relatório, incluindo autenticação |
| P3-07 | Corrigido | `domain.py`; `serializers/__init__.py` | Uma regra de overdue usada por detalhe/lista/relatórios; casos done/cancelled |
| P3-08 | Corrigido | `validators/__init__.py` | Tipos, JSON, IDs, limites, enums e datas; testes de casos inválidos e fronteiras |
| P3-09 | Corrigido | `errors.py`; `database.py` | Rollback central/unidade de trabalho; falha ao excluir usuário restaura tarefas |
| P3-10 | Corrigido | `services/` | Session.get e select/scalars; sem Query.get; teste com DeprecationWarning como erro |
| P3-11 | Corrigido | `domain.py`; `models/`; `services/` | Relógio datetime.now(timezone.utc), normalização naive explícita; sem utcnow |
| P3-12 | Corrigido | `app.py` | Imports necessários explícitos; health e boot testados |
| P3-13 | Corrigido | `domain.py`; `validators/__init__.py` | Constantes compartilhadas e testes nos limites de título/prioridade |

### Transição de dados e limites

- P3-03: a escrita de senhas MD5 foi eliminada. A verificação legada existe exclusivamente para rehash no login válido, com rollback em falha. Registros existentes que nunca autenticarem precisam de reset/migração operacional. Nenhum banco real foi fornecido ou modificado.
- No e-commerce, senha em texto puro existente requer o comando explícito migrate-passwords sobre banco com backup; o teste valida migração idempotente. Não se finge que dados externos foram migrados.
- O LMS continua didático, com SQLite em memória e pagamento simulado. As transações são serializadas por conexão. FKs e 409 preservam histórico financeiro.
- O relatório geral do Task Manager usa consultas constantes e processamento em lote em memória. Isso elimina o N+1 observado; paginação/streaming e testes de carga não fizeram parte deste escopo.
- As dependências originais não foram modernizadas indiscriminadamente. O npm informou pacotes transitivos deprecated (como inflight, glob, npmlog e prebuild-install). Não foi feita auditoria completa de CVEs nem alegação de dependências sem vulnerabilidades.
- Validação realizada em Windows, Python 3.12.14, Node.js 24.22.3. Locks Python registram versões resolvidas; Express 4.22.1/sqlite3 5.1.7 vêm do package-lock. Outros sistemas operacionais e runtimes não foram certificados.
- O README de cada app documenta novas credenciais/permissões, migração e exceções de contrato. O token do Task Manager é assinado e temporizado por itsdangerous, sem ser apresentado como JWT.

## Checklist final

| Critério | Projeto 1 | Projeto 2 | Projeto 3 |
| --- | --- | --- | --- |
| Stack/domínio e inventário corretos | [x] | [x] | [x] |
| Auditoria com ≥5 achados e CRITICAL/HIGH | [x] | [x] | [x] |
| Arquivos/linhas e ordenação por severidade | [x] | [x] | [x] |
| APIs deprecated avaliadas | [x] N/A nas fontes | [x] N/A nas fontes | [x] Query.get/utcnow migrados |
| Pausa e aprovação antes de refatorar | [x] | [x] | [x] |
| Models, Routes/Views e Controllers separados | [x] | [x] | [x] |
| Configuração extraída e entry point claro | [x] | [x] | [x] |
| Error handling centralizado | [x] | [x] | [x] |
| Boot real e endpoints originais | [x] 19/19 | [x] 3/3 | [x] 22/22 |
| Testes de falha/segurança e logs | [x] | [x] | [x] |
| Limites e transição de dados registrados | [x] | [x] | [x] |

## Reproduzir

Siga a seção Como Executar do [README principal](../README.md). `python scripts/validate-all.py` recria os registros a partir do commit original e do código atual; os testes nunca usam banco do usuário. Não execute `--pre-refactor` no verificador de artefatos após a refatoração: essa opção exige o código antigo intacto.
