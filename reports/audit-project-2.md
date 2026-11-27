# Auditoria — ecommerce-api-legacy

## Metadados

- Projeto/raiz: `ecommerce-api-legacy/`, relativo à raiz deste repositório.
- Data: 2026-11-27.
- Snapshot: `6d1ce6248c3e956801010a89d8bdaab48029bf30`. Working tree: documentação e skill adicionadas; fontes originais sem alterações.
- Execução: OpenAI Codex nesta conversa, seguindo explicitamente [refactor-arch](../ecommerce-api-legacy/.agents/skills/refactor-arch/SKILL.md), fases 1 e 2. Não é transcrição de uma execução CLI independente nem revisão de outro agente.
- Método: leitura estática de fontes/manifests, inventário auxiliar executado e comparação com a análise inicial. Aplicação não executada nesta fase.
- Estado: aguardando revisão humana; fase 3 não iniciada.

## Fase 1 — PROJECT ANALYSIS

```text
PHASE 1: PROJECT ANALYSIS
Project: ecommerce-api-legacy
Source files: 3
Physical lines: 180
HTTP contracts: 3
Phase reached: 2 (human review pending)
```

- Stack: JavaScript CommonJS + Express ^4.18.2 e sqlite3 ^5.1.6 declarados em package.json. package-lock.json resolve Express 4.22.1 e sqlite3 5.1.7. Node disponível: v24.22.3; dependências da app ainda não instaladas/validadas.
- Domínio: LMS: venda de cursos, matrícula, pagamentos simulados e relatório financeiro (não loja de produtos apesar do nome da pasta).
- Banco: SQLite :memory:, cinco tabelas; schema/seed por initDb. Reiniciar perde dados por desenho do boilerplate.
- Arquitetura: AppManager concentra banco, rotas, negócio e relatório. app.js compõe e escuta; utils.js reúne configuração, pseudo-hash e cache.
- Contagem: [inventário JSON com hashes](evidence/inventory-project-2.json). Linhas físicas incluem vazias; skill, dependências e arquivos não fonte são excluídos. Todos os arquivos fonte listados foram inspecionados.
- Limitação: ausência de baseline dinâmica; nenhum teste de endpoint/boot aprovado ainda. Python/Node disponíveis não provam que dependências da aplicação funcionam.

### Contratos originais a caracterizar e preservar

Inventário estático; HEAD/OPTIONS automáticos não contam. Campos/status/efeitos detalhados serão capturados no original isolado antes da mudança. As exceções de segurança abaixo fazem parte do escopo submetido à aprovação.

| Método | URL | Declaração no snapshot | Fluxo/contrato observado |
| --- | --- | --- | --- |
| POST | `/api/checkout` | `ecommerce-api-legacy/src/AppManager.js:28` | usr/eml/pwd/c_id/card; 200 {msg,enrollment_id}; 400 pagamento recusado/campos ausentes; 404 curso |
| GET | `/api/admin/financial-report` | `ecommerce-api-legacy/src/AppManager.js:80` | 200 lista com course/revenue/students; alunos com student/paid |
| DELETE | `/api/users/:id` | `ecommerce-api-legacy/src/AppManager.js:131` | 200 texto; original exclui somente usuário, deixando vínculos |

## Resumo

| CRITICAL | HIGH | MEDIUM | LOW | Total |
| --- | --- | --- | --- | --- |
| 2 | 5 | 3 | 2 | 12 |

## Findings

Confiança alta na localização e descrição estáticas de todos os achados. Impactos dinâmicos, contagens de consultas e correções ainda serão testados; não se afirma exploração executada.

### P2-01 — [CRITICAL] Checkout registra cartão completo e chave

- Catálogo: AP-02; playbook: T02.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:43-46](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L43-L46); [ecommerce-api-legacy/src/utils.js:1-7](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/utils.js#L1-L7).
- Descrição: O log interpola card e paymentGatewayKey em texto; configuração contém credenciais literais de exemplo.
- Impacto e alcance: Dados enviados no checkout passam para logs; não há evidência de gateway real ou credencial de produção.
- Recomendação: Remover material sensível do log, manter IDs e configurar valores necessários por ambiente; não carregar segredos sem uso.
- Validação planejada (não executada): Capturar stdout/stderr em checkout e confirmar que cartão, senha e chave não aparecem.
- Confiança: alta; inspeção estática.

### P2-02 — [CRITICAL] God class concentra infraestrutura, HTTP e negócio

- Catálogo: AP-04; playbook: T04.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:4-137](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L4-L137).
- Descrição: A mesma classe abre banco, cria schema/seed, registra endpoints, processa pagamento/matrícula e monta relatório.
- Impacto e alcance: Colapso de separação MVC/SOLID conforme escala do enunciado; componentes não podem ser testados isoladamente.
- Recomendação: Compor app factory, rotas/controllers, repositories, serviço de checkout e simulador de pagamento injetado.
- Validação planejada (não executada): Testar checkout com banco temporário/simulador; app só escuta após inicialização resolvida.
- Confiança: alta; inspeção estática.

### P2-03 — [HIGH] Transformação própria usada como hash de senha

- Catálogo: AP-03; playbook: T03.
- Evidência: [ecommerce-api-legacy/src/utils.js:17-23](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/utils.js#L17-L23); [ecommerce-api-legacy/src/AppManager.js:66-71](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L66-L71); [ecommerce-api-legacy/src/AppManager.js:18](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L18).
- Descrição: badCrypto repete fragmento base64 e trunca; cadastro usa senha padrão quando ausente; seed guarda texto puro.
- Impacto e alcance: Colisões previsíveis e ausência de salt/custo adequado; armazenamento não protege senha.
- Recomendação: Usar crypto.scrypt com salt e exigir senha no cadastro; recriar seeds do banco em memória com hash adequado.
- Validação planejada (não executada): Hashes distintos para mesma senha, rejeição de senha ausente e verificação de senha incorreta.
- Confiança: alta; inspeção estática.

### P2-04 — [HIGH] Checkout confirma escritas independentes

- Catálogo: AP-06; playbook: T06.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:50-74](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L50-L74).
- Descrição: Usuário, matrícula, pagamento e log são gravados em statements sem transação conjunta; erro do audit_log é ignorado.
- Impacto e alcance: Falha pode deixar cadastro/matrícula sem pagamento ou resposta de sucesso sem auditoria.
- Recomendação: Validar antes de gravar e envolver escritas em transação serializada por conexão, com rollback.
- Validação planejada (não executada): Injetar falha em pagamento/auditoria e conferir ausência de resíduos; executar dois checkouts concorrentes sem mistura de transações.
- Confiança: alta; inspeção estática.

### P2-05 — [HIGH] Operações administrativas e identidade sem autorização

- Catálogo: AP-14; playbook: T14.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:40](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L40); [ecommerce-api-legacy/src/AppManager.js:73-80](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L73-L80); [ecommerce-api-legacy/src/AppManager.js:131-136](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L131-L136).
- Descrição: Relatório financeiro e exclusão são abertos; checkout associa usuário existente somente pelo email.
- Impacto e alcance: Cliente pode consultar finanças/excluir usuário ou atribuir matrícula a terceiro sem provar identidade.
- Recomendação: Token administrativo por ambiente nas duas rotas sensíveis; verificar pwd do usuário existente antes de matricular.
- Validação planejada (não executada): Sem token/credencial inválida são rejeitados; checkout com email existente e senha incorreta não grava nada.
- Confiança: alta; inspeção estática.

### P2-06 — [HIGH] Exclusão mantém referências órfãs

- Catálogo: AP-06; playbook: T06.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:12-16](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L12-L16); [ecommerce-api-legacy/src/AppManager.js:131-136](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L131-L136).
- Descrição: DELETE remove apenas users, sem proteção referencial; resposta reconhece matrículas/pagamentos remanescentes.
- Impacto e alcance: Relatório perde vínculo nominal e dados financeiros ficam inconsistentes.
- Recomendação: Habilitar FKs e restringir exclusão de usuário com matrículas (409), preservando histórico; excluir usuário sem vínculos.
- Validação planejada (não executada): Usuário vinculado permanece com seus pagamentos após tentativa de exclusão; usuário sem vínculos é removido.
- Confiança: alta; inspeção estática.

### P2-07 — [HIGH] Cache global mutável sem limite nem consumidor

- Catálogo: AP-05; playbook: T05.
- Evidência: [ecommerce-api-legacy/src/utils.js:9-15](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/utils.js#L9-L15); [ecommerce-api-legacy/src/AppManager.js:59](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L59).
- Descrição: Cada checkout altera objeto global por usuário; nenhuma leitura funcional foi encontrada nas fontes.
- Impacto e alcance: Estado cresce sem política e é compartilhado entre instâncias/testes; tamanho real não foi medido.
- Recomendação: Remover cache sem função no produto e manter logging operacional sem dados sensíveis.
- Validação planejada (não executada): App/testes não compartilham cache; respostas e relatório não dependem dele.
- Confiança: alta; inspeção estática.

### P2-08 — [MEDIUM] N+1 no relatório financeiro

- Catálogo: AP-07; playbook: T07.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:83-106](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L83-L106).
- Descrição: Busca matrículas por curso e usuário/pagamento para cada matrícula.
- Impacto e alcance: Número de consultas cresce com cursos/matrículas.
- Recomendação: JOIN ou carga em lote e agregação de receita apenas PAID, evitando duplicar valores.
- Validação planejada (não executada): Comparar dados e queries em 1 e vários cursos; incluir curso sem matrícula e pagamento não pago.
- Confiança: alta; inspeção estática.

### P2-09 — [MEDIUM] Validação de checkout somente por presença

- Catálogo: AP-09; playbook: T09.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:29-46](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L29-L46).
- Descrição: Campos são testados por truthiness; card numérico passa e falha em startsWith no callback.
- Impacto e alcance: Entrada inválida provoca erro de runtime em vez de resposta controlada.
- Recomendação: Validar objeto JSON, strings e ID inteiro positivo antes de consultar; manter nomes externos.
- Validação planejada (não executada): null/array/cartão numérico/email inválido geram 400 sem gravação ou crash; cartão sintético recusado mantém 400.
- Confiança: alta; inspeção estática.

### P2-10 — [MEDIUM] Erros de callbacks ignorados ou classificados incorretamente

- Catálogo: AP-10; playbook: T10.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:37-40](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L37-L40); [ecommerce-api-legacy/src/AppManager.js:92-106](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L92-L106); [ecommerce-api-legacy/src/AppManager.js:133-135](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L133-L135).
- Descrição: Falha de banco vira 404 de curso; relatório usa enrollments.length sem verificar err; delete responde sucesso apesar de falha.
- Impacto e alcance: Pode mascarar indisponibilidade, produzir exceção ou informar operação não realizada.
- Recomendação: Adapters assíncronos propagam erro ao middleware central; separar not-found e erro SQL.
- Validação planejada (não executada): Falhas simuladas produzem uma resposta 500, nunca 404/sucesso; servidor permanece disponível.
- Confiança: alta; inspeção estática.

### P2-11 — [LOW] Nomes internos opacos no checkout

- Catálogo: AP-12; playbook: T12.
- Evidência: [ecommerce-api-legacy/src/AppManager.js:29-33](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L29-L33).
- Descrição: u/e/p/cid/cc exigem reconstruir o significado a cada leitura.
- Impacto e alcance: Prejudica manutenção do fluxo.
- Recomendação: Renomear variáveis para customerName/customerEmail/password/courseId/card, preservando payload original.
- Validação planejada (não executada): Requisição com usr/eml/pwd/c_id/card continua aceita nos casos válidos.
- Confiança: alta; inspeção estática.

### P2-12 — [LOW] totalRevenue sem uso

- Catálogo: AP-13; playbook: T13.
- Evidência: [ecommerce-api-legacy/src/utils.js:10](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/utils.js#L10); [ecommerce-api-legacy/src/utils.js:25](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/utils.js#L25); [ecommerce-api-legacy/src/AppManager.js:2](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/blob/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy/src/AppManager.js#L2).
- Descrição: Variável é apenas declarada, exportada e importada; relatório calcula sua própria receita.
- Impacto e alcance: Estado e dependência aparentes confundem a fonte do cálculo.
- Recomendação: Remover declaração/export/import após busca de referências.
- Validação planejada (não executada): Relatório mantém valores calculados a partir dos pagamentos, sem depender de estado global.
- Confiança: alta; inspeção estática.

## APIs deprecated/legacy

Nenhuma API deprecated confirmada nas três fontes próprias. Callbacks sqlite3 e Express 4 não são automaticamente deprecated. SQL já usa placeholders nos fluxos: não foi inventado achado de SQL injection. Não é uma auditoria de CVEs ou de compatibilidade de módulos nativos no Node 24.

## Cobertura da análise inicial

Referência: [análise anterior à skill](../docs/analise-inicial.md).

| ID inicial | Finding da auditoria | Resultado |
| --- | --- | --- |
| M2-01 | P2-01 | Confirmado por leitura do código |
| M2-02 | P2-08 | Confirmado por leitura do código |
| M2-03 | P2-09 | Confirmado por leitura do código |
| M2-04 | P2-11 | Confirmado por leitura do código |
| M2-05 | P2-12 | Confirmado por leitura do código |

## Plano MVC e compatibilidade

### Estrutura proposta
```text
src/app.js                  # factory sem listen automático ao importar
src/server.js               # inicialização aguardada e listener
src/config/                 # ambiente
src/database/               # schema, seed, transações e encerramento
src/routes/                 # contratos Express
src/controllers/            # checkout, financeiro e usuário
src/models/                 # repositories SQL
src/services/               # checkout e relatório
src/adapters/               # simulador de pagamento e hash de senha
src/middlewares/            # autenticação administrativa e erro
test/                       # contratos, integridade e falhas
```

### Compatibilidade submetida à revisão
Preservar três pares método/URL, campos externos usr/eml/pwd/c_id/card e campos de resposta de sucesso; continuar com SQLite em memória e pagamento simulado pela regra didática de prefixo. Não integrar gateway real.

- Remover dados sensíveis dos logs e configuração literal desnecessária.
- Exigir pwd válido para usuário novo e verificar senha ao reutilizar email existente; credencial incorreta retorna 401. Isso é uma mudança deliberada em relação à associação automática por email.
- Relatório financeiro e exclusão exigem token administrativo de ambiente sem valor padrão.
- Exclusão com matrículas retorna 409, preservando histórico; usuário sem vínculos pode ser excluído. Atualizar texto de sucesso para refletir integridade, sem afirmar que houve limpeza parcial.
- Transação engloba as escritas de checkout; pagamento recusado/erro não deixa cadastro ou matrícula parcial.
- Dados são voláteis e seeds serão criados com hashes adequados. Se surgir banco persistente fora deste boilerplate, interromper migração automática de badCrypto e definir reset controlado: a transformação legada não permite recuperar a senha original.

### Validação prevista
Executar o original e o refatorado em bancos em memória independentes; verificar boot após schema pronto. Cobrir checkout novo/existente, credencial incorreta, curso ausente/inativo, cartão sintético aprovado/recusado, corpo inválido, relatórios vazios/populados e exclusão livre/vinculada. Instrumentar consultas e falhas nas três escritas; confirmar rollback, segurança de logs e que falhas de callback não derrubam o processo. Verificar addon sqlite3 no Node disponível; se incompatível, usar runtime suportado e registrar versão real, sem fingir boot.

## Gate de aprovação

Fases 1/2 concluídas. Fase 3 não iniciada. Decisão humana: **pendente**.

A skill exige: “Pause após apresentar o relatório e peça confirmação explícita antes de iniciar a Fase 3.” A pergunta será apresentada no chat junto aos três relatórios. Aprovação deve abranger estrutura, correções de segurança e exceções de contrato acima. Registro de validação pós-refatoração será separado para preservar estas evidências do snapshot original.

## Atualização posterior ao snapshot

A fase 3 foi autorizada pelo aluno e executada. Consulte o [registro de aprovação](approval.md) e os [resultados da refatoração](refactoring-results.md). O estado pendente descrito acima pertence ao instante da auditoria original.
