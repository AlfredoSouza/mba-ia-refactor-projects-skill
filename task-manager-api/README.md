# Task Manager API — MVC

Flask + Flask-SQLAlchemy. Modelos e Blueprints foram preservados; regras, validação, serialização e transações foram extraídas para camadas próprias. Os 22 contratos originais foram exercitados via HTTP.

## Executar (PowerShell, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.lock.txt
$env:APP_SECRET_KEY = .\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(32))"
.\.venv\Scripts\python -m flask --app app init-db
.\.venv\Scripts\python -m flask --app app create-admin
.\.venv\Scripts\python app.py
```

Servidor em [localhost:5000](http://localhost:5000). `create-admin` solicita nome, email e senha sem senha padrão. Configure outra porta se estiver executando o e-commerce ao mesmo tempo. Variáveis estão em [.env.example](.env.example).

A chave deve permanecer estável no ambiente para manter tokens válidos entre reinícios; gere uma vez e configure fora do repositório. Importar a app não cria tabelas. O seed opcional solicita senha, cria um usuário comum e uma tarefa, e recusa banco já populado; não apaga dados.

## Autenticação e permissões

`POST /login` mantém `message`, `user`, `token`. O token agora é assinado com expiração de 3600 segundos por padrão, usando itsdangerous; não é anunciado como JWT. Envie `Authorization: Bearer <token>`.

| Recurso | Política |
| --- | --- |
| Índice, health, login e cadastro comum | Públicos; cadastro não permite autopromoção |
| Tarefas, buscas e stats | Usuário/manager veem e alteram próprias tarefas; admin acessa todas |
| Perfil e lista de usuários | Usuário/manager acessam o próprio; admin gerencia usuários |
| role/active e exclusão de usuário | Somente admin |
| Relatórios gerais | Admin e manager |
| Relatório individual | Próprio usuário, admin ou manager |
| Leitura de categorias | Autenticados |
| Escrita de categorias | Admin e manager |

Senhas/hashes não saem em JSON. Senhas novas usam scrypt; um login válido de registro MD5 existente faz rehash e commit na mesma unidade de trabalho. Um login inválido não altera o hash. Registros que nunca fizerem login continuam legados até migração/reset operacional; essa limitação está documentada nos resultados.

Tokens adulterados/expirados e usuários inativos são rejeitados; trocar a senha invalida tokens anteriores. Papéis são lidos do banco a cada request.

## Comportamento preservado

Excluir usuário também exclui suas tarefas, de forma atômica. Excluir categoria limpa o vínculo das tarefas. Regra de atraso é compartilhada; datas SQLite e strings públicas permanecem em UTC sem offset para compatibilidade. O relógio usa API atual e normaliza explicitamente essa fronteira.

## Testes

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

A suíte cobre permissões, adulteração/expiração de token, MD5 → scrypt, tipos/limites, atraso, rollback e contagens de consultas. Nenhum SMTP real é chamado. [Auditoria](../reports/audit-project-3.md) · [Resultados](../reports/refactoring-results.md).
