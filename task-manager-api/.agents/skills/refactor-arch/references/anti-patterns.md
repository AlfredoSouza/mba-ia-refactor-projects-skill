# Catálogo de anti-patterns

Classifique pelo impacto observado. CRITICAL: comprometimento grave de segurança ou colapso de separação de responsabilidades; HIGH: violação forte de MVC/SOLID, integridade ou segurança; MEDIUM: duplicação, validação ou custo moderado; LOW: legibilidade e manutenção local. Registre confiança e condições de alcance. Agrupe ocorrências da mesma causa raiz sem inflar contagens.

| ID | Padrão e severidade típica | Sinal verificável | Cuidados contra falsos positivos | Correção |
| --- | --- | --- | --- | --- |
| AP-01 | SQL injection — CRITICAL | Input controlável concatena/interpola SQL executada, especialmente login ou filtros. | Interpolação em expressão ORM parametrizada não equivale a SQL textual. ID já convertido em inteiro limita exploração; prefira evidência alcançável. | T01 |
| AP-02 | Segredos e dados sensíveis expostos — CRITICAL/HIGH | Credenciais no código; senha/hash em JSON; cartão/chave em logs; secret em health. | Não assumir que valor didático é chave real. Uma variável sem uso não comprova conexão em produção. Nunca repetir valores sensíveis no relatório. | T02 |
| AP-03 | Hash de senha inadequado — HIGH | Texto puro, MD5, base64 ou transformação própria em cadastro/autenticação. | Hash de checksum não é hash de senha. Avaliar armazenamento e verificação juntos. | T03 |
| AP-04 | God class / responsabilidades misturadas — HIGH, CRITICAL em concentração completa | Um objeto controla schema, SQL, HTTP, negócio, pagamento e relatório. Rotas extensas implementam regras e consultas. | Tamanho isolado não é causa suficiente. Mapear responsabilidades concretas e acoplamento. | T04 |
| AP-05 | Estado global mutável sem ciclo de vida — HIGH | Conexão SQL compartilhada entre requests, cache sem limite, dependências globais impedindo isolamento. | Extensão ORM global inicializada por app factory não é, por si só, conexão insegura. Verificar escopo real. | T05 |
| AP-06 | Unidade transacional incompleta — HIGH | Várias escritas relacionadas podem confirmar parcialmente; erro ignorado antes da resposta; conexão fica com transação aberta. | Um `commit` final sozinho não prova ausência de atomicidade; verificar BEGIN, rollback e concorrência. | T06 |
| AP-07 | Queries N+1 — MEDIUM | Consulta por entidade dentro de loop de listagem/relatório; lazy load repetido. | Identity map pode evitar parte dos SELECTs. Distinguir risco estático de contagem medida. | T07 |
| AP-08 | Regra/validação duplicada — MEDIUM | Mesmo predicado em rotas, model e helper, com divergências de atualização/criação. | Formatos públicos diferentes podem exigir serializers diferentes; não unificar contratos por conveniência. | T08 |
| AP-09 | Validação insuficiente — MEDIUM/HIGH | Checa apenas truthiness antes de operação tipada; aceita quantidade negativa, ID inválido ou campo inesperado sensível. | Classificar HIGH se houver corrupção/exploração demonstrável. Rejeitar formato inválido sem transformar regra comercial arbitrariamente. | T09 |
| AP-10 | Tratamento de erro disperso/incompleto — MEDIUM/HIGH | Catch genérico repetido, erro SQL ignorado, exceção crua ao cliente, sessão sem rollback. | `except` com rollback e tradução controlada pode ser correto; async callback exige propagação explícita. | T10 |
| AP-11 | API deprecated/legacy — MEDIUM | Uso de API marcada oficialmente como legacy/deprecated para a versão suportada. | Versão antiga de pacote ou callback não é automaticamente API deprecated. Confirmar fonte e substituto. | T11 |
| AP-12 | Nomes opacos / built-in ocultado — LOW | Variáveis de uma letra fora de contexto matemático, parâmetros genéricos que escondem domínio. | Não renomear campos públicos de payload junto com variáveis internas. | T12 |
| AP-13 | Literais de política e código morto — LOW | Limites/percentuais repetidos sem nome; imports/variáveis sem uso confirmado. | Seeds e exemplos podem ter valores literais legítimos; exclusão exige busca de usos. | T13 |
| AP-14 | Acesso privilegiado sem autorização real — CRITICAL/HIGH | Endpoint executa SQL livre/reset sem guarda; token fixo; role do body vira privilégio sem verificação. | Nome `/admin` não implementa autorização; presença de `login` não implica proteção das outras rotas. Mudança de contrato exige revisão. | T14 |

## Verificação de APIs deprecated

Registre símbolo, ocorrência, versão declarada/resolvida, status exato (legacy, deprecated ou removida), link oficial, substituto e teste de compatibilidade. Exemplos úteis, sem limitar o catálogo a Python/JS:

- SQLAlchemy `Query.get` é legacy na linha 2.x; usar `Session.get(Model, id)`. Para consultas novas, preferir `select` com `session.execute`/`scalars`, preservando 404 do contrato. Fontes: [SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html#sqlalchemy.orm.Query.get) e [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/en/stable/legacy-query/).
- `datetime.utcnow` depende da versão do Python para a classificação formal de depreciação. Verificar versão e política de timezone antes de trocar; misturar datas aware com coluna naive pode quebrar comparações. Consultar [Python datetime](https://docs.python.org/3/library/datetime.html#datetime.datetime.utcnow).
- Ausência de ocorrência confirmada é resultado válido. Não inventar API obsoleta para cumprir checklist; registrar o que foi procurado e marcar N/A com justificativa.

## Evidências

Use linhas do snapshot auditado e liste ocorrências complementares. Descreva entrada → uso → impacto. Quando não executar reprodução, escreva “inspeção estática”, não “exploração comprovada”. Dê prioridade a exemplos de regressão locais e não destrutivos, em banco temporário, na fase autorizada.
