# Arquitetura MVC alvo

## Responsabilidades

- **Model:** dados, persistência e invariantes do domínio. Pode incluir repositórios/adapters quando o framework não fornece abstração adequada. Não recebe request/response HTTP nem envia mensagens ao cliente.
- **View/Routes:** declara método/URL e adapta entrada/saída HTTP/JSON. Em API sem telas, roteamento e representação cumprem essa fronteira; não criar HTML artificial para “ter View”.
- **Controller:** coordena validação, caso de uso/model e resultado. Não contém SQL solta, regras extensas de relatório ou setup do banco.
- **Service opcional:** concentra caso de uso que coordena várias entidades/transação. Serve ao controller; não recriar um GodService gigante.
- **Config/infra:** carrega ambiente, cria conexão, transporte e logger. Entry point/composition root compõe dependências e inicia o servidor após dependências essenciais prontas.
- **Tratamento de erro:** traduz falhas de domínio e validação em respostas estáveis; rollback e encerramento de recursos permanecem nos donos da unidade de trabalho.

## Adaptação por stack

Flask: factory `create_app`, Blueprints de rotas, controllers/casos de uso, modelos ou repositories, config e error handlers. Conexões sqlite por contexto com teardown; Flask-SQLAlchemy mantém sua sessão integrada. Express: app factory exportável para testes, Router, controllers, models/repositories e middleware de erro; listener separado da composição. Outros frameworks seguem as mesmas responsabilidades respeitando seus mecanismos nativos.

Um projeto parcialmente organizado deve conservar o que já funciona. Usar SQLAlchemy existente não exige trocar ORM. SQLite em memória pode ser uma escolha legítima do boilerplate; não mudar banco/stack sem necessidade.

## Invariantes de compatibilidade

Preservar método/URL, campos externos aceitos, formato de respostas de sucesso, códigos legítimos, semântica de exclusão, regras financeiras e datas. Renomear variável interna não autoriza renomear payload. Não trocar POST de checkout por uma API nova apenas para simplificar testes.

Correções de segurança podem exigir mudar respostas: remover senha/hash de JSON, exigir credencial administrativa e recusar SQL arbitrária. Liste essas exceções no relatório e submeta-as junto ao plano. Nunca conservar exposição sensível em nome de compatibilidade, nem declarar uma resposta 404 acidental como endpoint validado.

Mudança de hash precisa tratar banco existente: migrar de forma controlada, oferecer reset ou verificar formato legado e rehash no login, conforme o plano aprovado. Seeds só em ambiente explicitamente didático/teste. Configuração deve falhar claramente quando faltar credencial necessária; não colocar segredo padrão como fallback.

## Testes após aprovação

1. Antes/depois: mesma tabela de contratos, casos válidos e erros esperados; cada handler original aparece na cobertura.
2. Boot real em loopback e porta livre; aguardar prontidão, executar requests e encerrar o processo iniciado pelo teste.
3. Banco isolado e determinístico; rollback de escrita parcial e integridade na exclusão; não depender da ordem acidental dos testes.
4. Não vazar senha/hash/chave/cartão na resposta ou log. Não acionar SMTP/gateway externos.
5. Para N+1, medir queries com dataset de mais de uma entidade e distinguir custo constante de caches ocasionais.
6. Registre resultado real, comando e exit code. Se não houver runtime/dependência disponível, marque bloqueio específico e não preencha “aplicação funciona”.
