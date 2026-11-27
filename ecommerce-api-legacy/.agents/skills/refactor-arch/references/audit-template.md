# Template de auditoria

Preencha com evidência real. O relatório é um artefato de fase 2, anterior à refatoração; não reescreva linhas antigas como se fossem do código novo. Registre verificação pós-refatoração em seção/arquivo separado.

```markdown
# Auditoria — nome do projeto

## Metadados
- Projeto e raiz:
- Data:
- Commit/snapshot e working tree:
- Execução: agente/ferramenta, skill utilizada e fase alcançada
- Método: inspeção estática; comandos dinâmicos somente se realmente executados
- Estado: aguardando revisão humana; código da aplicação não alterado

## Fase 1 — PROJECT ANALYSIS
- Linguagem/framework e evidência:
- Versões declaradas/resolvidas:
- Domínio:
- Banco e ciclo de vida:
- Arquitetura observada:
- Arquivos analisados e linhas físicas (método de contagem):
- Entry point e contratos HTTP:
- Limitações do ambiente:

## Resumo
| CRITICAL | HIGH | MEDIUM | LOW | Total |
| --- | --- | --- | --- | --- |
| contagem | contagem | contagem | contagem | soma |

## Findings
### ID — [SEVERIDADE] Título específico
- Catálogo: AP-NN; playbook: TNN.
- Evidência: caminho e linhas exatos do snapshot.
- Descrição: operação e fluxo observados, com trecho mínimo quando útil.
- Impacto e alcance: consequência e condições reais.
- Recomendação: transformação concreta, sem mudar o produto por inferência.
- Validação planejada: cenário e resultado esperado, ainda não executados.
- Confiança: alta/média; evidência estática ou dinâmica.

## APIs deprecated/legacy
Símbolo, versão, localização, fonte oficial, substituto. N/A justificado se ausente.

## Cobertura da análise inicial
| ID inicial | Finding da auditoria | Evidência/resultado |
| --- | --- | --- |

## Plano MVC e compatibilidade
Responsabilidades alvo; mudanças por domínio; contratos preservados;
correções de segurança com impacto público; tratamento de dados legados;
plano de boot, endpoints, casos negativos, rollback e consultas.

## Gate de aprovação
Fases 1/2 concluídas. Fase 3 não iniciada.
Pedido de confirmação apresentado no chat com link para este relatório.
Decisão humana: pendente (registrar resposta real e escopo quando ocorrer).
```

Uma tabela detalhada pode substituir as subseções por finding se contiver todos os campos. Mantenha totais e IDs verificáveis. O número mínimo exigido pelo solicitante é critério de cobertura, nunca autorização para fabricar um problema.
