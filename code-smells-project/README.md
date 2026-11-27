# API de e-commerce — MVC

Flask + SQLite. Rotas adaptam HTTP; controllers coordenam casos de uso; models executam SQL parametrizada; services implementam pedido/transação, autenticação e relatório. Os 19 contratos originais foram exercitados via HTTP.

## Executar (PowerShell, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock.txt
$env:ADMIN_TOKEN = .\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(32))"
.\.venv\Scripts\python -m flask --app app init-db
# Opcional, somente banco vazio; solicita senha sintética de demonstração:
.\.venv\Scripts\python -m flask --app app seed-demo
.\.venv\Scripts\python app.py
```

Servidor em [localhost:5000](http://localhost:5000). Schema e seed são explícitos; importar a aplicação não cria nem apaga dados. Variáveis estão em [.env.example](.env.example); exporte-as no ambiente. A inicialização não depende de carregar esse arquivo automaticamente.

## Compatibilidade e segurança

- URLs/métodos e respostas públicas legítimas preservados; senha, chave e caminho interno saíram do JSON.
- Produtos aceitam atualização parcial; campos fornecidos passam pela mesma validação da criação. Entradas inválidas retornam 400 e ausentes, 404.
- Pedido valida quantidade positiva, agrega itens repetidos e debita estoque em transação. Cancelar status preserva a regra original: não há reposição automática de estoque.
- Exclusão de produto continua permitida; itens antigos usam o fallback original de nome desconhecido. Não houve mudança silenciosa dessa regra comercial.
- Administração exige `Authorization: Bearer <ADMIN_TOKEN>`. Reset também requer `ENABLE_ADMIN_RESET=1`.
- `POST /admin/query` é desabilitado por padrão. Com `ENABLE_ADMIN_QUERY=1` e token, aceita somente `{"operation":"counts"}`. SQL fornecida pelo cliente nunca é executada.
- Senhas novas usam scrypt. Para um banco legado, faça backup e execute explicitamente `python -m flask --app app migrate-passwords`. O comando foi testado em dados sintéticos; bancos do aluno não foram modificados.

## Testes

Com o ambiente ativo, na raiz deste projeto:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

Da raiz do repositório, os scripts [check-python.py](../scripts/check-python.py) e [validate-all.py](../scripts/validate-all.py) registram boot HTTP, comparação com o original e regressões em bancos descartáveis. [Auditoria](../reports/audit-project-1.md) · [Resultados](../reports/refactoring-results.md).
