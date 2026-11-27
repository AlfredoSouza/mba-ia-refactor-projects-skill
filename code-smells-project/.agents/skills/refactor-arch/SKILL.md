---
name: refactor-arch
description: Analisa e audita a arquitetura de uma aplicação, produz achados com evidências e refatora para MVC após revisão humana do relatório. Use para auditoria e refatoração arquitetural de projetos existentes, adaptando-se à linguagem e ao framework detectados.
---

# refactor-arch

Execute três fases sequenciais sobre o projeto indicado pelo usuário ou o diretório atual. A skill é independente de nomes de projetos e de uma stack específica. Preserve contratos públicos e comportamento válido; apresente explicitamente correções de segurança que mudam respostas ou pré-requisitos.

## Fase 1 — Análise (somente leitura do projeto)

Leia [análise de projeto](references/project-analysis.md). Registre raiz, commit e alterações locais. Identifique stack, versões declaradas/resolvidas, domínio, banco, entradas, rotas e responsabilidades por leitura do código. Use [scripts/inventory.py](scripts/inventory.py) como inventário auxiliar: ele lê arquivos, não importa nem executa a aplicação. Nunca use só o nome da pasta para inferir o domínio.

Imprima `PHASE 1: PROJECT ANALYSIS` com stack, arquitetura, contagem real de fontes e principais fluxos. Diferencie inspeção estática de resultados de execução. Antes de usar um runtime ou instalar dependências, verifique disponibilidade e permissões; comandos desconhecidos ou ausentes são limitações, não testes aprovados.

## Fase 2 — Auditoria e revisão humana

Leia o [catálogo](references/anti-patterns.md) e o [template de relatório](references/audit-template.md). Examine fluxos completos, confirmando sinais com arquivo e linhas. Consulte documentação oficial para classificar APIs deprecated/legacy; não confunda API antiga com removida. Descarte falsos positivos. Não invente achados para cumprir cotas.

Produza relatório com resumo, findings ordenados CRITICAL → HIGH → MEDIUM → LOW, evidências, impacto, transformação recomendada e validação. Use IDs estáveis e commit da evidência. Inclua proposta MVC, riscos de compatibilidade, plano de testes e correspondência com eventual análise inicial fornecida pelo usuário.

Salve apenas os artefatos de auditoria solicitados no destino informado (ou apresente-os no chat). Não altere código, configurações, dependências, seeds ou dados da aplicação nas fases 1 e 2. A geração do relatório não autoriza refatorar.

**Pause após apresentar o relatório e peça confirmação explícita antes de iniciar a Fase 3.** Mostre o escopo concreto e as mudanças de comportamento propostas. A autorização inicial para auditar ou usar esta skill não substitui a revisão do relatório. Para múltiplos projetos, pode solicitar uma aprovação conjunta depois que os relatórios de todos estiverem disponíveis. Se o usuário aprovar esse conjunto, não repetir a pergunta para as mesmas alterações.

Ao aguardar aprovação, finalize a resposta com os links dos relatórios e a pergunta. Não simule resposta positiva, não dispare refatoração em background e não marque a fase 3 como concluída. Se solicitado apenas auditar, termine na fase 2.

## Fase 3 — Refatoração e validação

Somente após a aprovação, leia [guidelines MVC](references/mvc-guidelines.md) e o [playbook](references/refactoring-playbook.md). Confirme que os arquivos continuam correspondendo ao relatório; alterações do usuário devem ser preservadas. Se a evidência ficou desatualizada, revise o plano afetado.

1. Registre uma baseline executável em ambiente local isolado: boot e contratos HTTP existentes. Use banco temporário e transporte falso para email/pagamentos. Nunca envie mensagens reais ou efetue pagamentos como parte dos testes.
2. Crie testes de caracterização dos fluxos e falhas relevantes. Defina quais diferenças são correções aprovadas, por exemplo remoção de senha da resposta; não escreva testes exigindo manter vulnerabilidades.
3. Refatore por domínio em passos pequenos. Preserve rotas/métodos, payloads legítimos e semântica de negócio, exceto mudanças de segurança explicitamente revisadas. Reutilize camadas úteis existentes; mover tudo para pastas novas não prova MVC.
4. Valide imports/build quando aplicável, boot real e **cada endpoint original**, comparando status, campos relevantes e efeitos no banco. Verifique ausência de erros em runtime, rollback, validações, dados sensíveis e regressões de consultas.
5. Reavalie cada finding: corrigido, parcialmente corrigido ou pendente, com evidência. Registre comandos, ambiente, resultados reais e falhas. Não declare “zero anti-patterns” com base somente em busca textual ou existência de pastas.
6. Entregue diff, estrutura antes/depois, checklist e logs sem credenciais. Commit/push apenas no escopo autorizado pelo usuário. A skill não concede autorização para publicação.

## Recursos

- `references/project-analysis.md`: descoberta e levantamento de contratos; fase 1.
- `references/anti-patterns.md`: sinais, severidade, contraexemplos e checagem de APIs; fase 2.
- `references/audit-template.md`: evidências e formato de auditoria; fase 2.
- `references/mvc-guidelines.md`: arquitetura alvo e compatibilidade; fase 3.
- `references/refactoring-playbook.md`: transformações com antes/depois; fase 3.
- `scripts/inventory.py`: inventário determinístico auxiliar, somente leitura.
