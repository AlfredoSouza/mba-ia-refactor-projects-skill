# Playbook de refatoração

Use somente após a revisão e aprovação da fase 2. Os exemplos abaixo são trechos de transformação, não aplicações completas. Adapte os símbolos ao projeto e mantenha seus contratos. Não copie uma estrutura incompatível com a stack detectada. A linguagem exemplifica o padrão; não limita onde ele se aplica.

## T01 — SQL interpolada → parâmetros (AP-01)

Antes, Python:

```python
row = connection.execute("SELECT * FROM users WHERE email = '" + email + "'").fetchone()
```

Depois:

```python
row = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
```

Equivalente Node/sqlite3: `db.get(sql, [email], callback)`. Parâmetros representam valores, não nomes de coluna/tabela: use allowlist para identificadores. Verifique senha fora do predicado SQL, com verificador de hash. Teste aspas como conteúdo literal e login inválido sem bypass.

## T02 — Dados sensíveis expostos → configuração e projeção pública (AP-02)

Antes:

```python
app.config['SECRET_KEY'] = 'exemplo-inseguro'
return {'id': user.id, 'password': user.password}
```

Depois:

```python
import os
app.config['SECRET_KEY'] = os.environ['APP_SECRET_KEY']
return {'id': user.id, 'name': user.name}
```

Node, antes/depois de log:

```javascript
// Antes
console.log({ card, gatewayKey, enrollmentId });
// Depois
logger.info({ enrollmentId }, 'checkout_processed');
```

`logger` deve ser dependência configurada; não adicionar biblioteca sem necessidade. Manter os campos públicos legítimos, removendo apenas material sensível aprovado. Documentar env sem valores reais em `.env.example`; não colocar segredo fixo de fallback. Testar respostas e captura de logs. Credencial usada em teste deve ser sintética e não comprometida como credencial de produção.

## T03 — Hash próprio/fraco → hash de senha (AP-03)

Antes:

```python
password_hash = hashlib.md5(password.encode()).hexdigest()
valid = password_hash == hashlib.md5(candidate.encode()).hexdigest()
```

Depois, em aplicação Flask com Werkzeug disponível:

```python
from werkzeug.security import generate_password_hash, check_password_hash
password_hash = generate_password_hash(password, method='scrypt')
valid = check_password_hash(password_hash, candidate)
```

Em Node, usar `crypto.scrypt` assíncrono com salt aleatório e comparação constante do tamanho correto, ou biblioteca de hash já aprovada. Testar que senhas iguais geram salts diferentes, senha incorreta falha e hash não sai em JSON. Definir migração/reset de registros legados; trocar a função sem tratar dados existentes pode bloquear logins.

## T04 — Rota/God class → composição MVC (AP-04)

Antes, Express:

```javascript
app.post('/checkout', (req, res) => {
  db.run('INSERT INTO orders (customer_id) VALUES (?)', [req.body.customer_id],
    function (err) { if (err) return res.status(500).end(); res.json({ id: this.lastID }); });
});
```

Depois:

```javascript
// routes: declara contrato e delega
router.post('/checkout', checkoutController.create);
// controller: checkoutService é injetado; repository encapsula SQL no service
const create = async (req, res, next) => {
  try {
    const result = await checkoutService.create(req.body);
    res.json(result);
  } catch (error) {
    next(error);
  }
};
```

No Flask, Blueprint delega a controller/caso de uso e modelos usam sqlite/ORM. Separe por domínio, mantendo serviço adicional apenas onde houver coordenação. Verifique que rotas não importam SQL diretamente e que modelos não dependem de `request`/`response`. Não reduzir a refatoração a mover o God class inteiro para `controllers/`.

## T05 — Conexão global → ciclo de vida explícito (AP-05)

Antes:

```python
connection = sqlite3.connect('database.db', check_same_thread=False)
def get_db():
    return connection
```

Depois:

```python
import sqlite3
from flask import current_app, g

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE_PATH'])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(error=None):
    connection = g.pop('db', None)
    if connection is not None:
        connection.close()

# Na app factory
app.teardown_appcontext(close_db)
```

Não recriar schemas/seeds a cada request. Node: injetar conexão/repository, controlar transação e encerramento; cache só se necessário, com dono e limite. Testar isolamento entre apps/testes e ausência de transação pendurada após falha.

## T06 — Escritas parciais → unidade transacional (AP-06)

Antes:

```python
connection.execute('INSERT INTO orders (total) VALUES (?)', (total,))
connection.commit()
connection.execute('UPDATE stock SET quantity = quantity - ? WHERE id = ?', (count, product_id))
connection.commit()
```

Depois:

```python
with connection:
    connection.execute('INSERT INTO orders (total) VALUES (?)', (total,))
    cursor = connection.execute(
        'UPDATE stock SET quantity = quantity - ? WHERE id = ? AND quantity >= ?',
        (count, product_id, count),
    )
    if cursor.rowcount != 1:
        raise InsufficientStockError()
```

O contexto pressupõe conexão transacional, não autocommit incondicional. Valide quantidade inteira positiva e agregue itens duplicados antes do débito. SQLAlchemy: uma unidade de trabalho com commit/rollback. Node/sqlite: BEGIN/COMMIT/ROLLBACK via wrapper que serialize a transação completa por conexão; enfileirar cada statement isoladamente não impede interleaving entre requests. Não manter transação aberta durante chamada remota. Testar erro no segundo passo sem resíduo do primeiro.

## T07 — N+1 → busca agregada ou em lote (AP-07)

Antes:

```python
for user in users:
    task_count = Task.query.filter_by(user_id=user.id).count()
    output.append({'id': user.id, 'task_count': task_count})
```

Depois:

```python
from sqlalchemy import select, func
rows = db.session.execute(
    select(User.id, func.count(Task.id))
    .outerjoin(Task, Task.user_id == User.id)
    .group_by(User.id)
).all()
output = [{'id': user_id, 'task_count': count} for user_id, count in rows]
```

Preservar também os demais campos do contrato real. Para entidades relacionadas, eager loading ou duas consultas em lote podem ser mais claras que um JOIN gigante. Evitar multiplicação cartesiana de pagamentos/receita. Medir queries com zero, um e vários registros, comparar resultado e não só desempenho.

## T08 — Regra duplicada → função de domínio compartilhada (AP-08)

Antes:

```python
is_late = task.due_date is not None and task.due_date < now and task.status not in ('done', 'cancelled')
# A mesma expressão reaparece em listagem, detalhe e relatório.
```

Depois:

```python
def is_overdue(task, now):
    return (task.due_date is not None
            and task.due_date < now
            and task.status not in ('done', 'cancelled'))

is_late = is_overdue(task, clock.now())
```

Injetar relógio facilita testar datas sem sleep. Preservar a política timezone existente até migrar consistentemente modelo, entrada e serialização. Testar caso sem prazo, prazo igual a agora e tarefa encerrada. Para validação compartilhada, separar campo obrigatório na criação e opcional na atualização.

## T09 — Truthiness → validação de tipo e domínio (AP-09)

Antes:

```javascript
if (!req.body.card) return res.status(400).send('Bad Request');
const approved = req.body.card.startsWith('4');
```

Depois:

```javascript
const { card } = req.body;
if (typeof card !== 'string' || !/^\d{13,19}$/.test(card)) {
  return next(new ValidationError('Invalid card format'));
}
const approved = paymentSimulator.authorize(card);
```

O intervalo ilustrativo de dígitos deve ser validado contra o domínio; não criar uma regra comercial universal. No Python, verificar objeto JSON, string/int/float finitos, limites e enum; bool não deve passar como inteiro de quantidade. Testar null, array, campo ausente, tipo errado e limite de domínio sem efeitos persistidos.

## T10 — Erros dispersos → tradução central e rollback (AP-10)

Antes:

```python
try:
    db.session.commit()
except Exception as error:
    return {'error': str(error)}, 500
```

Depois:

```python
try:
    db.session.commit()
except Exception:
    db.session.rollback()
    raise

@app.errorhandler(Exception)
def unexpected_error(error):
    if isinstance(error, HTTPException):
        return {'error': error.description}, error.code
    app.logger.exception('Unexpected application error')
    return {'error': 'Internal server error'}, 500
```

Importar `HTTPException` de Werkzeug e tratar erros de domínio/validação separadamente no projeto. Não transformar 404/405 em 500. Express 4: callbacks devem chamar `next(error)` e handlers async precisam encaminhar rejeições; middleware de erro vem depois das rotas. Testar falha SQL simulada, rollback e uma única resposta sem conteúdo sensível.

## T11 — API legacy → equivalente moderno (AP-11)

Antes, Flask-SQLAlchemy:

```python
user = User.query.get(user_id)
```

Depois:

```python
user = db.session.get(User, user_id)
if user is None:
    raise UserNotFoundError(user_id)
```

A tradução HTTP de `UserNotFoundError` preserva o 404 existente. A referência oficial está no catálogo. Não fazer atualização em massa de dependências como atalho. Verificar instância encontrada, ausente e comportamento de transação; uma API legacy pode continuar funcionando e ainda merecer migração, sem ser descrita como removida.

## T12 — Nomes opacos → nomes do domínio (AP-12)

Antes:

```javascript
let u = req.body.usr;
let e = req.body.eml;
let cid = req.body.c_id;
```

Depois:

```javascript
const { usr: customerName, eml: customerEmail, c_id: courseId } = req.body;
```

Preservar campos de wire format. Python: trocar argumento interno `id` por `product_id` exige ajustar binding do route ou usar adaptador; testar a chamada real para não criar `unexpected keyword argument`.

## T13 — Literais/código morto → política nomeada e limpeza (AP-13)

Antes:

```python
import os, sys, json  # não usados no módulo
if len(title) < 3 or len(title) > 200:
    raise InvalidTitleError()
```

Depois:

```python
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
if not MIN_TITLE_LENGTH <= len(title) <= MAX_TITLE_LENGTH:
    raise InvalidTitleError()
```

Usar constantes existentes quando apropriado; não criar duplicatas em cada módulo. Procurar usos antes de remover exports. Testar limites; renomear taxa de desconto não autoriza alterar seu valor.

## T14 — Operação privilegiada aberta → autorização verificável (AP-14)

Antes:

```javascript
router.get('/admin/report', reportController.get);
```

Depois:

```javascript
router.get('/admin/report', authenticate, requireRole('admin'), reportController.get);
```

Os middlewares precisam existir e verificar credenciais reais; nomes não implementam autenticação. Reutilize o mecanismo do projeto; caso inexista, apresente alternativas e impacto no relatório antes de criar um contrato novo. Token fixo e role enviada pelo próprio cliente não autenticam autoridade. Não testar com conta real.

SQL arbitrária/reset de banco não se tornam seguros somente por mudança de pasta. Proponha operações administrativas limitadas ou desativação controlada do comportamento perigoso, explicitando alteração de contrato e preservando URL quando necessário. Testar ausência de credencial, credencial inválida, papel insuficiente e operação autorizada em banco descartável.
