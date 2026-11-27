# Análise inicial — antes da construção da skill

Data: 2026-11-27. Base: `6d1ce6248c3e956801010a89d8bdaab48029bf30`.

Inspeção direta do código assistida pelo Codex, anterior à execução da skill. Estes achados servem como baseline independente do catálogo que será escrito. Não se afirma que o aluno realizou sozinho esta inspeção; a revisão humana está pendente. Nenhuma aplicação foi alterada ou executada nesta etapa.

As linhas são do commit base e os caminhos são relativos à raiz do repositório. A classificação segue o enunciado. São cinco achados por projeto, com um CRITICAL/HIGH, dois MEDIUM e dois LOW.

## Projeto 1 — code-smells-project

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M1-01 | CRITICAL | `code-smells-project/models.py:105-111` | Login concatena email e senha na SQL. Entradas da requisição podem mudar o predicado de autenticação; parametrizar e separar verificação de senha. |
| M1-02 | MEDIUM | `code-smells-project/models.py:171-200` | Consulta itens por pedido e produto por item durante a listagem. A quantidade de queries cresce com os dados; substituir por leitura agregada ou em lote. |
| M1-03 | MEDIUM | `code-smells-project/controllers.py:24-96` | Validações repetidas em criação/edição de produto já divergem: edição não repete os limites de nome nem a validação de categoria. Centralizar validação preservando a semântica da operação. |
| M1-04 | LOW | `code-smells-project/models.py:256-262` | Limiares e percentuais de desconto aparecem como números sem nomes. Nomear a política e testar seus limites para facilitar manutenção. |
| M1-05 | LOW | `code-smells-project/controllers.py:14-20` | Parâmetro `id` oculta o built-in do Python e não expressa o domínio. Usar `produto_id` internamente sem mudar a URL pública. |

## Projeto 2 — ecommerce-api-legacy

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M2-01 | CRITICAL | `ecommerce-api-legacy/src/AppManager.js:43-46` | Log do checkout inclui número completo do cartão e chave do gateway. Remover dados sensíveis do log, mantendo apenas identificadores operacionais. Valores do boilerplate são exemplos; não se afirma que sejam credenciais reais. |
| M2-02 | MEDIUM | `ecommerce-api-legacy/src/AppManager.js:83-106` | Relatório busca matrículas por curso e usuário/pagamento por matrícula. Consultas aninhadas têm crescimento N+1; agrupar dados com JOIN sem multiplicar receitas. |
| M2-03 | MEDIUM | `ecommerce-api-legacy/src/AppManager.js:29-46` | Validação verifica somente presença. Cartão numérico passa no teste inicial e falha no `startsWith`, dentro do callback. Validar tipos e conteúdo na borda. |
| M2-04 | LOW | `ecommerce-api-legacy/src/AppManager.js:29-33` | Variáveis `u`, `e`, `p`, `cid`, `cc` dificultam entender o checkout. Renomear variáveis internas mantendo os campos externos `usr`, `eml`, `pwd`, `c_id`, `card`. |
| M2-05 | LOW | `ecommerce-api-legacy/src/AppManager.js:2` e `ecommerce-api-legacy/src/utils.js:10` | `totalRevenue` é declarado/exportado/importado sem uso no fluxo. Remover código morto, verificando todas as referências. |

## Projeto 3 — task-manager-api

| ID | Severidade | Localização | Problema e justificativa |
| --- | --- | --- | --- |
| M3-01 | HIGH | `task-manager-api/models/user.py:27-32` | Senhas são tratadas com MD5 sem salt/custo adaptativo. Usar hash de senha apropriado e definir tratamento de registros legados. |
| M3-02 | MEDIUM | `task-manager-api/routes/report_routes.py:53-67` | Uma consulta de tasks é executada para cada usuário no relatório. Agregar por usuário para evitar N+1. |
| M3-03 | MEDIUM | `task-manager-api/routes/task_routes.py:30-39` e `:71-80` | A regra de atraso é duplicada nas rotas apesar de existir `Task.is_overdue` em `models/task.py:50-60`. Centralizar a regra para evitar respostas divergentes. |
| M3-04 | LOW | `task-manager-api/app.py:7` | Importações agrupadas incluem `os`, `sys` e `json` sem uso nesse arquivo. Remover dependências visuais desnecessárias e manter importações explícitas. |
| M3-05 | LOW | `task-manager-api/routes/task_routes.py:96-114` e `task-manager-api/utils/helpers.py:110-116` | Limites e defaults já definidos nos helpers são repetidos em literais nas rotas. Consolidar constantes sem mudar os limites de negócio. |

## Próximo passo

Construir a skill a partir de padrões gerais, sem embutir estes caminhos, números de linha ou contagens esperadas. Executá-la novamente sobre os três projetos, comparar os achados com esta baseline e apresentar o relatório antes de autorizar mudanças no código.
