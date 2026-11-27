# Auditoria — code-smells-project

## Metadados

- Projeto/raiz: `code-smells-project/`, relativo à raiz deste repositório.
- Data: 2026-11-27.
- Snapshot: `6d1ce6248c3e956801010a89d8bdaab48029bf30`. Working tree: documentação e skill adicionadas; fontes originais sem alterações.
- Execução: OpenAI Codex nesta conversa, seguindo explicitamente [refactor-arch](../code-smells-project/.agents/skills/refactor-arch/SKILL.md), fases 1 e 2. Não é transcrição de uma execução CLI independente nem revisão de outro agente.
- Método: leitura estática de fontes/manifests, inventário auxiliar executado e comparação com a análise inicial. Aplicação não executada nesta fase.
- Estado: aguardando revisão humana; fase 3 não iniciada.

## Fase 1 — PROJECT ANALYSIS

```text
PHASE 1: PROJECT ANALYSIS
Project: code-smells-project
Source files: 4
Physical lines: 780
HTTP contracts: 19
Phase reached: 2 (human review pending)
```

- Stack: Python + Flask 3.1.1; flask-cors 5.0.1 (requirements.txt). sqlite3 da biblioteca padrão. Versões Python dos requisitos não fixadas; bibliotecas da app ainda não instaladas/medidas.
- Domínio: E-commerce: produtos, usuários, pedidos, itens e relatório de vendas.
- Banco: SQLite em loja.db; quatro tabelas; conexão global e criação/seed dentro de get_db.
- Arquitetura: Quatro módulos planos: app declara rotas e administração; controllers adapta HTTP e valida; models mistura SQL/regras/DTO; database mantém conexão e schema.
- Contagem: [inventário JSON com hashes](evidence/inventory-project-1.json). Linhas físicas incluem vazias; skill, dependências e arquivos não fonte são excluídos. Todos os arquivos fonte listados foram inspecionados.
- Limitação: ausência de baseline dinâmica; nenhum teste de endpoint/boot aprovado ainda. Python/Node disponíveis não provam que dependências da aplicação funcionam.

### Contratos originais a caracterizar e preservar

Inventário estático; HEAD/OPTIONS automáticos não contam. Campos/status/efeitos detalhados serão capturados no original isolado antes da mudança. As exceções de segurança abaixo fazem parte do escopo submetido à aprovação.

| Método | URL | Declaração no snapshot | Fluxo/contrato observado |
| --- | --- | --- | --- |
| GET | `/` | `code-smells-project/app.py:32` | Índice e links da API |
| GET | `/health` | `code-smells-project/app.py:30` | Estado e contagens; remover informações sensíveis |
| GET | `/produtos` | `code-smells-project/app.py:11` | Lista de produtos |
| GET | `/produtos/busca` | `code-smells-project/app.py:12` | Filtros q/categoria/preço; lista de produtos |
| GET | `/produtos/<int:id>` | `code-smells-project/app.py:13` | Detalhe de produto ou 404 |
| POST | `/produtos` | `code-smells-project/app.py:14` | JSON de produto; cria registro |
| PUT | `/produtos/<int:id>` | `code-smells-project/app.py:15` | JSON de atualização; altera produto |
| DELETE | `/produtos/<int:id>` | `code-smells-project/app.py:16` | Exclusão de produto |
| GET | `/usuarios` | `code-smells-project/app.py:18` | Lista; excluir senha da representação |
| GET | `/usuarios/<int:id>` | `code-smells-project/app.py:19` | Detalhe; excluir senha |
| POST | `/usuarios` | `code-smells-project/app.py:20` | nome/email/senha; cadastro |
| POST | `/login` | `code-smells-project/app.py:21` | email/senha; autenticação |
| POST | `/pedidos` | `code-smells-project/app.py:23` | usuario_id/itens; pedido e débito de estoque |
| GET | `/pedidos` | `code-smells-project/app.py:24` | Pedidos com itens |
| GET | `/pedidos/usuario/<int:usuario_id>` | `code-smells-project/app.py:25` | Pedidos filtrados por usuário |
| PUT | `/pedidos/<int:pedido_id>/status` | `code-smells-project/app.py:26` | status; alteração de estado |
| GET | `/relatorios/vendas` | `code-smells-project/app.py:28` | Totais e política de desconto |
| POST | `/admin/reset-db` | `code-smells-project/app.py:47` | Exclusão dos dados; restringir acesso |
| POST | `/admin/query` | `code-smells-project/app.py:59` | sql; substituir execução livre por consulta administrativa limitada |

## Resumo

| CRITICAL | HIGH | MEDIUM | LOW | Total |
| --- | --- | --- | --- | --- |
| 3 | 4 | 3 | 2 | 12 |

## Findings

Confiança alta na localização e descrição estáticas de todos os achados. Impactos dinâmicos, contagens de consultas e correções ainda serão testados; não se afirma exploração executada.

### P1-01 — [CRITICAL] SQL injection em autenticação e filtros

- Catálogo: AP-01; playbook: T01.
- Evidência: [code-smells-project/models.py:105-111](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L105-L111); [code-smells-project/models.py:285-297](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L285-L297).
- Descrição: Email/senha e filtros de busca entram em SQL concatenada; o caminho do login recebe strings da requisição.
- Impacto e alcance: Pode alterar o predicado de autenticação ou ler dados fora do filtro pretendido.
- Recomendação: Parametrizar toda SQL, separar autenticação da consulta e manter allowlists para identificadores.
- Validação planejada (não executada): Aspas em email/nome devem ser dados; login inválido deve falhar e filtros legítimos manter resultados.
- Confiança: alta; inspeção estática.

### P1-02 — [CRITICAL] Senha e configuração sensível em respostas

- Catálogo: AP-02; playbook: T02.
- Evidência: [code-smells-project/models.py:72-103](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L72-L103); [code-smells-project/controllers.py:264-292](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L264-L292); [code-smells-project/app.py:6-9](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/app.py#L6-L9).
- Descrição: DTOs de usuário incluem senha; health publica secret_key e db_path; a chave é literal no entry point.
- Impacto e alcance: Qualquer cliente desses endpoints obtém informação sensível; os valores do boilerplate são exemplos, não credenciais de produção comprovadas.
- Recomendação: Remover senha/segredo/caminho interno dos DTOs, extrair configuração e desligar debug por padrão.
- Validação planejada (não executada): Percorrer JSON de usuários/login/health e confirmar ausência desses campos, preservando demais campos públicos.
- Confiança: alta; inspeção estática.

### P1-03 — [CRITICAL] Administração destrutiva acessível sem guarda

- Catálogo: AP-14; playbook: T14.
- Evidência: [code-smells-project/app.py:47-78](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/app.py#L47-L78).
- Descrição: Reset exclui quatro tabelas e /admin/query executa SQL enviada pelo cliente, sem autenticação/autorização.
- Impacto e alcance: Acesso HTTP permite alterar/apagar dados ou consultar campos privados.
- Recomendação: Exigir credencial administrativa configurada; desabilitar SQL livre e limitar consultas a operações predefinidas; reset apenas em ambiente didático habilitado.
- Validação planejada (não executada): Sem token: 401; token inválido: 401; recurso desabilitado: 403; reset autorizado somente em banco descartável.
- Confiança: alta; inspeção estática.

### P1-04 — [HIGH] Senha armazenada e comparada em texto puro

- Catálogo: AP-03; playbook: T03.
- Evidência: [code-smells-project/models.py:105-131](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L105-L131); [code-smells-project/database.py:75-84](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/database.py#L75-L84).
- Descrição: Cadastro grava a senha recebida e login compara na SQL; seeds também usam texto puro.
- Impacto e alcance: Vazamento do banco compromete diretamente as senhas.
- Recomendação: Adotar scrypt com salt; migrar registros locais existentes de forma explícita e atualizar seeds sintéticos.
- Validação planejada (não executada): Senhas iguais geram hashes distintos; login correto funciona após migração e incorreto falha.
- Confiança: alta; inspeção estática.

### P1-05 — [HIGH] Conexão global compartilhada sem encerramento

- Catálogo: AP-05; playbook: T05.
- Evidência: [code-smells-project/database.py:4-12](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/database.py#L4-L12).
- Descrição: get_db mantém uma conexão global com check_same_thread=False, sem teardown por requisição.
- Impacto e alcance: Requests compartilham transação/estado e testes não conseguem isolar aplicações com segurança.
- Recomendação: Conexão por contexto Flask e fechamento no teardown; schema/seed fora do accessor.
- Validação planejada (não executada): Duas instâncias com bancos temporários permanecem isoladas; conexão fecha inclusive após falha.
- Confiança: alta; inspeção estática.

### P1-06 — [HIGH] Invariantes e rollback incompletos na criação de pedido

- Catálogo: AP-06; playbook: T06.
- Evidência: [code-smells-project/models.py:133-169](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L133-L169); [code-smells-project/controllers.py:188-220](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L188-L220).
- Descrição: Validação não exige quantidade inteira positiva nem agrega produto repetido. Débitos ocorrem depois de checagens separadas; não há rollback explícito no caminho de erro.
- Impacto e alcance: Quantidade negativa aumenta estoque; itens repetidos podem ultrapassar estoque e falhas deixam transação pendente na conexão compartilhada. Há commit final: não se afirma commit por item.
- Recomendação: Validar/agregar itens, conferir usuário/produto, debitar estoque condicionalmente e usar unidade transacional com rollback.
- Validação planejada (não executada): Negativo/zero/bool e estoque insuficiente são rejeitados; produto repetido é agregado; falha no segundo item não deixa pedido nem débito parcial.
- Confiança: alta; inspeção estática.

### P1-07 — [HIGH] Módulo de persistência acumula negócio e representação

- Catálogo: AP-04; playbook: T04.
- Evidência: [code-smells-project/models.py:133-273](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L133-L273); [code-smells-project/controllers.py:24-96](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L24-L96); [code-smells-project/app.py:47-78](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/app.py#L47-L78).
- Descrição: models coordena estoque, preços, descontos e monta JSON; controllers repetem regras; app contém SQL administrativa.
- Impacto e alcance: Mudanças de negócio atravessam HTTP e persistência, dificultando testes e manutenção por domínio.
- Recomendação: Separar repositories/models por domínio, services para pedido/relatório, controllers e rotas com composição explícita.
- Validação planejada (não executada): Testar pedido e desconto sem request; rotas não devem executar SQL e modelos não devem importar Flask request.
- Confiança: alta; inspeção estática.

### P1-08 — [MEDIUM] N+1 nas listagens de pedidos

- Catálogo: AP-07; playbook: T07.
- Evidência: [code-smells-project/models.py:171-233](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L171-L233).
- Descrição: Para cada pedido busca itens; para cada item busca o produto.
- Impacto e alcance: Custo de consultas cresce com pedidos/itens. Contagem dinâmica ainda não medida.
- Recomendação: Buscar relações em lote ou JOIN e reutilizar montagem para listagem geral e por usuário.
- Validação planejada (não executada): Comparar conteúdo e número de queries com 1 e vários pedidos; custo deve permanecer limitado por consultas em lote.
- Confiança: alta; inspeção estática.

### P1-09 — [MEDIUM] Validação de produto duplicada e divergente

- Catálogo: AP-08; playbook: T08.
- Evidência: [code-smells-project/controllers.py:24-96](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L24-L96).
- Descrição: Criação valida tamanho de nome/categoria; atualização repete somente parte dessas regras.
- Impacto e alcance: Mesmo produto pode obedecer regras diferentes conforme o endpoint usado.
- Recomendação: Validador compartilhado com campos obrigatórios na criação e opcionais na edição.
- Validação planejada (não executada): Cobrir nome curto/longo, categoria inválida, preço/estoque negativos e update parcial válido.
- Confiança: alta; inspeção estática.

### P1-10 — [MEDIUM] Erros genéricos expõem detalhes e confundem entradas inválidas

- Catálogo: AP-10; playbook: T10.
- Evidência: [code-smells-project/controllers.py:5-12](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L5-L12); [code-smells-project/controllers.py:111-126](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L111-L126); [code-smells-project/app.py:76-78](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/app.py#L76-L78).
- Descrição: Exceções são devolvidas como str(e); conversão de filtro numérico inválido cai em resposta 500.
- Impacto e alcance: Detalhes SQL/runtime saem ao cliente; erro de entrada aparenta falha do servidor.
- Recomendação: Traduzir erros de domínio/validação e centralizar erro inesperado com mensagem pública estável.
- Validação planejada (não executada): Filtro numérico inválido retorna 400; falha SQL simulada retorna 500 sem SQL/segredos; 404/405 permanecem distintos.
- Confiança: alta; inspeção estática.

### P1-11 — [LOW] Política de desconto codificada em números soltos

- Catálogo: AP-13; playbook: T13.
- Evidência: [code-smells-project/models.py:256-262](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/models.py#L256-L262).
- Descrição: Limiares e percentuais aparecem diretamente em condicionais.
- Impacto e alcance: Dificulta revisar a política e seus limites.
- Recomendação: Nomear faixas/taxas e manter os valores atuais.
- Validação planejada (não executada): Testar valores abaixo, iguais e acima dos três limiares.
- Confiança: alta; inspeção estática.

### P1-12 — [LOW] Identificador genérico oculta built-in

- Catálogo: AP-12; playbook: T12.
- Evidência: [code-smells-project/controllers.py:14-20](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project/controllers.py#L14-L20).
- Descrição: Parâmetro id oculta o built-in Python e não identifica o domínio.
- Impacto e alcance: Reduz legibilidade local.
- Recomendação: Renomear para produto_id internamente, adaptando o binding da rota.
- Validação planejada (não executada): GET/PUT/DELETE com ID real continuam chamando o handler sem erro de argumento.
- Confiança: alta; inspeção estática.

## APIs deprecated/legacy

Não foi identificada ocorrência confirmada de API deprecated nas quatro fontes próprias para as versões declaradas. sqlite3.execute e Flask add_url_rule não foram classificados como deprecated apenas pelo estilo procedural. Não é auditoria de CVEs das dependências.

## Cobertura da análise inicial

Referência: [análise anterior à skill](../docs/analise-inicial.md).

| ID inicial | Finding da auditoria | Resultado |
| --- | --- | --- |
| M1-01 | P1-01 | Confirmado por leitura do código |
| M1-02 | P1-08 | Confirmado por leitura do código |
| M1-03 | P1-09 | Confirmado por leitura do código |
| M1-04 | P1-11 | Confirmado por leitura do código |
| M1-05 | P1-12 | Confirmado por leitura do código |

## Plano MVC e compatibilidade

### Estrutura proposta
```text
app.py                      # entry point/factory
config.py                   # ambiente e defaults não sensíveis
database.py                 # conexão por contexto e inicialização explícita
routes/                     # produtos, usuários, pedidos, administração, saúde
controllers/                # coordenação dos casos de uso
models/                     # persistência por domínio
services/                   # pedido transacional e relatório
validators/                 # tipos e regras de entrada compartilhadas
errors.py                   # tradução HTTP central
tests/                      # contratos e regressões
```

### Compatibilidade submetida à revisão
Preservar os 19 pares método/URL, campos legítimos, categorias, status e descontos atuais. Os nomes internos podem mudar com adaptação do binding. As exceções propostas são:

- Remover senha, secret_key e caminho do banco do JSON; não manter vazamento por compatibilidade.
- Rejeitar entrada inválida com 400 e entidade ausente com 404; normalizar erros inesperados sem detalhes internos.
- Proteger /admin/* com token de ambiente (sem valor padrão). Reset depende também de habilitação explícita para uso didático.
- Manter /admin/query registrada, mas desabilitada por padrão (403). Quando habilitada e autenticada, aceitar somente consultas predefinidas por allowlist, sem SQL arbitrária; documentar o novo corpo e os 400 de operações não permitidas.
- Migrar senhas em texto puro para scrypt em comando explícito sobre cópia local; não apagar dados existentes. Seeds apenas em banco didático.
- Validar quantidade positiva e agregar itens repetidos; falhas revertem pedido, itens e estoque.

### Validação prevista
Caracterizar as 19 rotas no original isolado e repetir após refatoração, incluindo status/campos/efeitos persistidos. Exercitar CRUD, login válido/inválido, pedido com múltiplos itens, relatório/descontos, buscas, inexistentes e administração autorizada/negada. Boot HTTP em loopback; SQLite temporário; testes de rollback/concorrência, queries e ausência de segredos. A resposta de segurança 401/403 dos endpoints administrativos será testada deliberadamente, não contada como sucesso funcional de uma operação permitida.

## Gate de aprovação

Fases 1/2 concluídas. Fase 3 não iniciada. Decisão humana: **pendente**.

A skill exige: “Pause após apresentar o relatório e peça confirmação explícita antes de iniciar a Fase 3.” A pergunta será apresentada no chat junto aos três relatórios. Aprovação deve abranger estrutura, correções de segurança e exceções de contrato acima. Registro de validação pós-refatoração será separado para preservar estas evidências do snapshot original.

## Atualização posterior ao snapshot

A fase 3 foi autorizada pelo aluno e executada. Consulte o [registro de aprovação](approval.md) e os [resultados da refatoração](refactoring-results.md). O estado pendente descrito acima pertence ao instante da auditoria original.
