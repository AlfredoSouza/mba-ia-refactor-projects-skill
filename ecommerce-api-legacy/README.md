# LMS API — MVC

Node.js/Express + SQLite. Venda de cursos com pagamento **simulado**, matrícula e relatório financeiro. A God class foi substituída por app factory, rotas/controllers, serviços, repositories e adapters.

## Executar (PowerShell, Node.js/npm)

Validado em Node.js 24.22.3. Na pasta deste projeto:

```powershell
npm ci --no-audit --no-fund
$env:ADMIN_TOKEN = node -e "process.stdout.write(require('node:crypto').randomBytes(32).toString('hex'))"
$env:DEMO_SEED = "1"
$env:DEMO_PASSWORD = node -e "process.stdout.write(require('node:crypto').randomBytes(24).toString('hex'))"
npm start
```

Servidor em [localhost:3000](http://localhost:3000). Banco em memória por padrão: os dados são descartados ao encerrar. O seed é opcional e só roda quando explicitamente habilitado; a senha gerada acima pertence somente ao usuário de demonstração.

Variáveis em [.env.example](.env.example) devem ser exportadas no ambiente; não há carregamento automático do arquivo. `ADMIN_TOKEN` é obrigatório. Não é necessário gateway ou SMTP.

## Contratos

| Método/URL | Comportamento |
| --- | --- |
| POST /api/checkout | `usr`, `eml`, `pwd`, `c_id`, `card`; retorna `msg` e `enrollment_id` |
| GET /api/admin/financial-report | Token administrativo; lista de cursos, receita e alunos |
| DELETE /api/users/:id | Token administrativo; 409 se houver matrículas, 404 se ausente, 200 ao excluir usuário sem vínculos |

Checkout usa a regra didática original: cartão sintético começando com 4 é aprovado; os demais são recusados. Nenhum pagamento real é efetuado. A senha é obrigatória e verificada ao reutilizar email existente. Não há cartão/senha/chave em logs.

As escritas de usuário, matrícula, pagamento e auditoria são atômicas. A conexão serializa unidades completas, inclusive leituras, evitando interleaving entre requests. Relatório usa uma consulta, sem N+1.

Senhas novas e seed usam scrypt com salt aleatório. Não há migração automática de um banco persistente externo com badCrypto: esse formato requer reset controlado. O boilerplate original utiliza banco em memória.

## Testes

```powershell
npm test
node ../scripts/check-node.cjs
```

O segundo comando compara os três contratos com a baseline salva; a mudança aprovada na exclusão verifica o efeito no banco. Tudo usa loopback, banco em memória e dados sintéticos.

[Auditoria](../reports/audit-project-2.md) · [Resultados](../reports/refactoring-results.md). O npm informou depreciações em dependências transitivas do lock original; elas estão registradas como limitação, sem alegação de auditoria completa de dependências.
