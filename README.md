# Refatoração arquitetural com a skill refactor-arch

Desafio do MBA Full Cycle IA usando **OpenAI Codex**. Base auditada: `6d1ce6248c3e956801010a89d8bdaab48029bf30`.

**Três projetos refatorados em MVC, 44 contratos HTTP e 25 testes de regressão aprovados.** A skill está copiada nos três projetos, os relatórios originais foram preservados e a aprovação da fase 3 foi registrada.

[Enunciado original](docs/enunciado-original.md) · [Repositório base](https://github.com/devfullcycle/mba-ia-refactor-projects-skill) · [Resultados detalhados](reports/refactoring-results.md)

## Análise Manual

Inspeção direta dos códigos assistida pelo Codex, registrada **antes da construção da skill** em [docs/analise-inicial.md](docs/analise-inicial.md). O aluno aprovou os relatórios e planos antes da fase 3; não se atribui ao aluno uma análise feita sozinho. Os cinco achados iniciais de cada projeto incluem um CRITICAL/HIGH, dois MEDIUM e dois LOW. As linhas abaixo pertencem ao commit base, anterior à refatoração.

### Projeto 1 — code-smells-project

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M1-01 | CRITICAL | `code-smells-project/models.py:105-111` | Login concatena email e senha na SQL. Entradas da requisição podem mudar o predicado de autenticação; parametrizar e separar verificação de senha. |
| M1-02 | MEDIUM | `code-smells-project/models.py:171-200` | Consulta itens por pedido e produto por item durante a listagem. A quantidade de queries cresce com os dados; substituir por leitura agregada ou em lote. |
| M1-03 | MEDIUM | `code-smells-project/controllers.py:24-96` | Validações repetidas em criação/edição de produto já divergem: edição não repete os limites de nome nem a validação de categoria. Centralizar validação preservando a semântica da operação. |
| M1-04 | LOW | `code-smells-project/models.py:256-262` | Limiares e percentuais de desconto aparecem como números sem nomes. Nomear a política e testar seus limites para facilitar manutenção. |
| M1-05 | LOW | `code-smells-project/controllers.py:14-20` | Parâmetro `id` oculta o built-in do Python e não expressa o domínio. Usar `produto_id` internamente sem mudar a URL pública. |

### Projeto 2 — ecommerce-api-legacy

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M2-01 | CRITICAL | `ecommerce-api-legacy/src/AppManager.js:43-46` | Log do checkout inclui número completo do cartão e chave do gateway. Remover dados sensíveis do log, mantendo apenas identificadores operacionais. Valores do boilerplate são exemplos; não se afirma que sejam credenciais reais. |
| M2-02 | MEDIUM | `ecommerce-api-legacy/src/AppManager.js:83-106` | Relatório busca matrículas por curso e usuário/pagamento por matrícula. Consultas aninhadas têm crescimento N+1; agrupar dados com JOIN sem multiplicar receitas. |
| M2-03 | MEDIUM | `ecommerce-api-legacy/src/AppManager.js:29-46` | Validação verifica somente presença. Cartão numérico passa no teste inicial e falha no `startsWith`, dentro do callback. Validar tipos e conteúdo na borda. |
| M2-04 | LOW | `ecommerce-api-legacy/src/AppManager.js:29-33` | Variáveis `u`, `e`, `p`, `cid`, `cc` dificultam entender o checkout. Renomear variáveis internas mantendo os campos externos `usr`, `eml`, `pwd`, `c_id`, `card`. |
| M2-05 | LOW | `ecommerce-api-legacy/src/AppManager.js:2` e `ecommerce-api-legacy/src/utils.js:10` | `totalRevenue` é declarado/exportado/importado sem uso no fluxo. Remover código morto, verificando todas as referências. |

### Projeto 3 — task-manager-api

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M3-01 | HIGH | `task-manager-api/models/user.py:27-32` | Senhas são tratadas com MD5 sem salt/custo adaptativo. Usar hash de senha apropriado e definir tratamento de registros legados. |
| M3-02 | MEDIUM | `task-manager-api/routes/report_routes.py:53-67` | Uma consulta de tasks é executada para cada usuário no relatório. Agregar por usuário para evitar N+1. |
| M3-03 | MEDIUM | `task-manager-api/routes/task_routes.py:30-39` e `:71-80` | A regra de atraso é duplicada nas rotas apesar de existir `Task.is_overdue` em `models/task.py:50-60`. Centralizar a regra para evitar respostas divergentes. |
| M3-04 | LOW | `task-manager-api/app.py:7` | Importações agrupadas incluem `os`, `sys` e `json` sem uso nesse arquivo. Remover dependências visuais desnecessárias e manter importações explícitas. |
| M3-05 | LOW | `task-manager-api/routes/task_routes.py:96-114` e `task-manager-api/utils/helpers.py:110-116` | Limites e defaults já definidos nos helpers são repetidos em literais nas rotas. Consolidar constantes sem mudar os limites de negócio. |

## Construção da Skill

A ferramenta escolhida é OpenAI Codex. O caminho `.agents/skills/refactor-arch/` segue a [convenção de skills do Codex](https://learn.chatgpt.com/docs/build-skills), adaptação permitida pelo enunciado. O nome `refactor-arch` e `SKILL.md` são preservados.

A skill foi construída no primeiro projeto e copiada integralmente para os outros dois:

- [code-smells-project](code-smells-project/.agents/skills/refactor-arch/SKILL.md)
- [ecommerce-api-legacy](ecommerce-api-legacy/.agents/skills/refactor-arch/SKILL.md)
- [task-manager-api](task-manager-api/.agents/skills/refactor-arch/SKILL.md)

### Design e referências

| Recurso | Responsabilidade |
| --- | --- |
| SKILL.md | Fase 1: análise; fase 2: auditoria e pausa; fase 3: MVC e validação após aprovação |
| references/project-analysis.md | Heurísticas de stack, domínio, banco, contagem e contratos |
| references/anti-patterns.md | 14 padrões, severidades, evidências e prevenção de falsos positivos |
| references/audit-template.md | Findings rastreáveis, totais, plano, compatibilidade e decisão humana |
| references/mvc-guidelines.md | Responsabilidades de Model, View/Routes, Controller e infraestrutura |
| references/refactoring-playbook.md | 14 transformações com exemplos antes/depois |
| scripts/inventory.py | Inventário somente leitura de fontes, linhas físicas e hashes |

O catálogo cobre SQL injection, exposição de dados, senha fraca, God class, estado global, transações, N+1, duplicação, validação, erros, APIs legacy/deprecated, nomes, literais/código morto e autorização. A seleção parte dos problemas observados, mas os recursos não contêm nomes dos três projetos, linhas ou contagens esperadas.

A independência de stack vem da análise de manifests e responsabilidades reais antes de escolher a transformação. Em Flask, usar Blueprints/factory e SQLite ou ORM já presente; em Express, Router/factory, repositories e middleware de erro. No Task Manager, aproveitar os modelos existentes. Não basta criar pastas MVC mantendo toda lógica concentrada.

### Cuidados e dificuldades resolvidas

- Distinguir domínio pelo código: o projeto chamado ecommerce-api-legacy vende cursos.
- Distinguir versões declaradas, lockfile e runtime instalado; não confundir inventário estático com boot.
- Não classificar interpolação em expressão ORM parametrizada como SQL injection; não chamar callbacks de deprecated.
- Confirmar Query.get na documentação oficial e condicionar depreciação de utcnow ao Python disponível.
- A fase 2 só grava seus relatórios autorizados; não altera fontes, dependências, seed ou dados da aplicação.
- O validador oficial de skills exigiu PyYAML, ausente no Python auxiliar. A dependência foi instalada em pasta de ferramentas fora deste repositório e as três cópias passaram.
- O roteiro de aprovação explicita mudanças de segurança e integridade que afetam contratos, em vez de escondê-las na reorganização de arquivos.

## Resultados

As três fases foram executadas pelo **OpenAI Codex nesta conversa**, seguindo a skill criada. Não houve uma execução independente de agente pelo CLI nem agentes paralelos. A fase 2 terminou com uma pergunta ao aluno; a resposta “seguir” autorizou a fase 3. [Registro de aprovação](reports/approval.md).

### Auditoria anterior à refatoração

| Projeto | Fontes / linhas físicas originais | CRITICAL | HIGH | MEDIUM | LOW | Total |
| --- | --- | --- | --- | --- | --- | --- |
| [E-commerce](reports/audit-project-1.md) | 4 / 780 | 3 | 4 | 3 | 2 | 12 |
| [LMS](reports/audit-project-2.md) | 3 / 180 | 2 | 5 | 3 | 2 | 12 |
| [Task Manager](reports/audit-project-3.md) | 15 / 1158 | 2 | 3 | 6 | 2 | 13 |
| Total | 22 / 2118 | 7 | 12 | 12 | 6 | 37 |

Os 15 achados iniciais foram reencontrados e mapeados nos relatórios. As auditorias permanecem como snapshot anterior à refatoração. [Reavaliação individual dos 37 achados](reports/refactoring-results.md): **36 corrigidos; 1 com transição legada parcial**. No Task Manager, novas senhas usam scrypt; registros MD5 existentes migram após login válido e os demais requerem reset/migração operacional. Não se declara “zero anti-patterns”.

### Antes e depois

| Projeto | Antes | Depois implementado | Fontes / linhas depois |
| --- | --- | --- | --- |
| E-commerce | Quatro módulos planos; SQL/regras/JSON misturados; conexão global | Rotas/controllers por domínio, models, serviços transacionais, validação, config/erros e conexão por contexto | 23 / 797 |
| LMS | AppManager concentra banco, endpoints, checkout e relatório | Factory/listener, routes/controllers, repositories, services/adapters, transação serializada e middleware | 15 / 393 |
| Task Manager | Models/Blueprints, com regras e commits nas rotas | ORM preservado; controllers/services/serializers/validators, autenticação, configuração e relógio comum | 31 / 1138 |

As contagens posteriores incluem testes próprios e excluem dependências/skill. Linhas físicas incluem comentários e vazias; não equivalem a cobertura de testes.

### Checklist e execução

| Critério | E-commerce | LMS | Task Manager |
| --- | --- | --- | --- |
| Linguagem/framework/domínio e inventário corretos | [x] | [x] | [x] |
| Relatório com arquivo/linhas, severidades e ≥5 achados | [x] | [x] | [x] |
| Cinco problemas iniciais reencontrados | [x] | [x] | [x] |
| APIs deprecated verificadas | [x] N/A nas fontes | [x] N/A nas fontes | [x] Query.get/utcnow migrados |
| Pausa e aprovação humana antes da fase 3 | [x] | [x] | [x] |
| Models, Routes/Views e Controllers separados | [x] | [x] | [x] |
| Configuração extraída e entry point claro | [x] | [x] | [x] |
| Error handling centralizado | [x] | [x] | [x] |
| Boot real em loopback | [x] | [x] | [x] |
| Endpoints originais exercitados via HTTP | [x] 19/19 | [x] 3/3 | [x] 22/22 |
| Testes de regressão aprovados | [x] 8/8 | [x] 8/8 | [x] 9/9 |
| Evidências salvas | [x] | [x] | [x] |

**44 contratos HTTP e 25 testes de regressão aprovados.** Os testes comparam status, campos/valores e efeitos no banco, além de verificar permissões, senhas, rollback, concorrência, validação e número de consultas. Datas variáveis e campos sensíveis removidos são normalizados na comparação; alterações administrativas aprovadas são verificadas separadamente. Nenhum SMTP ou pagamento real foi acionado.

| Evidência | E-commerce | LMS | Task Manager |
| --- | --- | --- | --- |
| Original em execução | [log](reports/evidence/baseline-project-1.log) | [log](reports/evidence/baseline-project-2.log) | [log](reports/evidence/baseline-project-3.log) |
| Refatorado via HTTP | [log](reports/evidence/http-project-1.log) | [log](reports/evidence/http-project-2.log) | [log](reports/evidence/http-project-3.log) |
| Regressões | [log](reports/evidence/regressions-project-1.log) | [log](reports/evidence/regressions-project-2.log) | [log](reports/evidence/regressions-project-3.log) |
| Inventário original | [JSON](reports/evidence/inventory-project-1.json) | [JSON](reports/evidence/inventory-project-2.json) | [JSON](reports/evidence/inventory-project-3.json) |
| Inventário final com hashes | [JSON](reports/evidence/refactored-inventory-project-1.json) | [JSON](reports/evidence/refactored-inventory-project-2.json) | [JSON](reports/evidence/refactored-inventory-project-3.json) |

[Resumo estruturado da validação](reports/evidence/validation-summary.json) · [Resultados, árvores e limites](reports/refactoring-results.md) · [Validação inicial das três cópias da skill](reports/evidence/phase-1-2-validation.txt).

### Comportamento entre stacks

A skill identificou o LMS pelo domínio, apesar do nome da pasta. No e-commerce, substituiu SQL concatenada e conexão global; no Express, desfez a God class e a cadeia de callbacks; no Task Manager, aproveitou ORM/Blueprints e extraiu regras das rotas. O mesmo catálogo e playbook orientaram três arquiteturas diferentes, sem embutir caminhos ou contagens dos projetos nas referências.

## Como Executar

### Pré-requisitos

Git, OpenAI Codex autenticado, Python 3.12 e Node.js/npm. Ambiente validado: Windows, Python 3.12.14, Node.js 24.22.3; Codex CLI disponível na preparação: 0.171.0-alpha.13.2.

Os manifests originais foram mantidos; requirements.lock.txt registra as versões Python efetivamente testadas. O npm informou depreciações transitivas do lock original; não foi feita auditoria completa de CVEs. Outros sistemas/runtimes não foram certificados.

### Reexecutar a skill

A partir da raiz do repositório, em PowerShell:

```powershell
Push-Location code-smells-project
codex '$refactor-arch'
Pop-Location

Push-Location ecommerce-api-legacy
codex '$refactor-arch'
Pop-Location

Push-Location task-manager-api
codex '$refactor-arch'
Pop-Location
```

As aspas simples preservam `$`. Informe ao agente o destino `../reports/audit-project-N.md`. Em uma nova execução, a skill analisa o estado atual e deve novamente parar para revisão antes de novas mudanças. Os relatórios entregues registram a execução sobre o commit original; não precisam ser sobrescritos para avaliar a entrega.

### Reproduzir todas as evidências

Na raiz, prepare dependências isoladas por projeto (os dois Flask têm versões diferentes):

```powershell
python -m pip install --target .runtime/python-p1 -r code-smells-project/requirements.lock.txt
python -m pip install --target .runtime/python-p3 -r task-manager-api/requirements.lock.txt
Push-Location ecommerce-api-legacy
npm ci --no-audit --no-fund
Pop-Location
python scripts/validate-all.py
```

O script extrai a versão original pelo Git em diretório temporário, executa baseline e refatorado via HTTP, roda as três suítes, salva logs e inventários em reports/evidence/ e retorna código diferente de zero se falhar. Não usa bancos existentes nem credenciais reais. Requer o histórico contendo o commit base; evite clone raso que o omita.

### Iniciar as aplicações

As instruções de ambiente, banco, credenciais e testes individuais estão nos READMEs de cada app:

- [E-commerce](code-smells-project/README.md): init-db, seed-demo opcional, migração explícita de senhas e administração limitada.
- [LMS](ecommerce-api-legacy/README.md): npm start, token administrativo, seed explícito e pagamento simulado.
- [Task Manager](task-manager-api/README.md): init-db, create-admin, login/token e política de permissões.

As 44 URLs/métodos foram preservadas. Remoção de dados sensíveis, autenticação, rejeição de entradas inválidas e integridade de exclusão são as exceções aprovadas e documentadas nos relatórios e READMEs.

## Ferramenta de IA e técnicas utilizadas

**OpenAI Codex:** leitura do enunciado/código, construção e execução orientada da skill, auditoria, refatoração MVC, criação dos testes e revisão das evidências. É uma das ferramentas obrigatórias aceitas pelo desafio.

Técnicas de prompt: contextualização com enunciado/código, decomposição em três fases, instruções estruturadas em SKILL.md, exemplos antes/depois nas referências (few-shot) e refinamento iterativo com resultados reais de execução. Git, PowerShell, Python/Node e validadores são auxiliares, não modelos adicionais. Não foram usados agentes paralelos nem atribuídas revisões a ferramentas que não participaram.
