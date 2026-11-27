"""HTTP characterization of every Flask route, against original or refactored code."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
BASE = '6d1ce6248c3e956801010a89d8bdaab48029bf30'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--project', type=int, choices=[1, 3], required=True)
parser.add_argument('--baseline', action='store_true')
args = parser.parse_args()
project = {1: 'code-smells-project', 3: 'task-manager-api'}[args.project]
runtime = ROOT / f'.runtime/python-p{args.project}'
if runtime.exists():
    sys.path.insert(0, str(runtime))

def normalize(value):
    # Remove only approved secret removals and nondeterministic clock/token fields.
    hidden = {'senha', 'password', 'token', 'secret_key', 'db_path', 'debug'}
    clocks = {'created_at', 'updated_at', 'criado_em', 'timestamp', 'generated_at'}
    if isinstance(value, dict):
        return {k: '<clock>' if k in clocks else normalize(v)
                for k, v in value.items() if k not in hidden}
    if isinstance(value, list):
        return [normalize(v) for v in value]
    return value

with tempfile.TemporaryDirectory(prefix='mvc-verify-') as directory:
    temporary = Path(directory)
    if args.baseline:
        source = temporary / project
        paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE, project], cwd=ROOT, text=True).splitlines()
        for path in paths:
            destination = temporary / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT))
    else:
        source = ROOT / project
    sys.path.insert(0, str(source))
    os.chdir(temporary)
    from werkzeug.serving import make_server, WSGIRequestHandler
    class QuietHandler(WSGIRequestHandler):
        def log(self, *unused, **kwargs):
            pass
    token = secrets.token_urlsafe(32)
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        if args.project == 1:
            if args.baseline:
                import database
                database.db_path = str(temporary / 'store.db')
                from app import app
                database.get_db()
            else:
                from app import create_app
                from database import init_db
                from seed import seed_demo
                app = create_app({'TESTING': True, 'DATABASE_PATH': str(temporary / 'store.db'),
                                  'ADMIN_TOKEN': token, 'ENABLE_ADMIN_RESET': True, 'ENABLE_ADMIN_QUERY': True})
                with app.app_context():
                    init_db()
                    seed_demo('synthetic-seed-password')
        else:
            if args.baseline:
                from app import app
            else:
                from app import create_app
                app = create_app({'TESTING': True, 'SECRET_KEY': token,
                                  'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + (temporary / 'tasks.db').as_posix()})
            from database import db
            from models.user import User
            with app.app_context():
                db.create_all()
                admin = User(name='Test Admin', email='admin@example.test', role='admin')
                admin.set_password('synthetic-admin-pass')
                db.session.add(admin)
                db.session.commit()
        app.config.update(TESTING=False, DEBUG=False)
        server = make_server('127.0.0.1', 0, app, request_handler=QuietHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        address = f'http://127.0.0.1:{server.server_port}'
        records, visited = [], set()
        authorization = token if args.project == 1 else None

        def request(method, path, body=None, expected=200, record=True, auth=True):
            headers = {'Content-Type': 'application/json'}
            if authorization and auth:
                headers['Authorization'] = 'Bearer ' + authorization
            req = Request(address + path, data=json.dumps(body).encode() if body is not None else None,
                          method=method, headers=headers)
            try:
                response = urlopen(req, timeout=10)
            except HTTPError as error:
                response = error
            with response:
                status, raw = response.status, response.read().decode()
            try:
                data = json.loads(raw)
            except ValueError:
                data = raw
            assert status == expected, f'{method} {path}: expected {expected}, got {status}'
            rule, unused = app.url_map.bind('localhost').match(path.split('?')[0], method=method, return_rule=True)
            visited.add((method, rule.rule))
            if record:
                records.append({'method': method, 'path': path, 'status': status, 'response': normalize(data)})
            return data

        try:
            request('GET', '/')
            if args.project == 1:
                request('GET', '/health')
                product = {'nome': 'Produto Teste', 'descricao': 'Caracterizacao', 'preco': 25.5, 'estoque': 10, 'categoria': 'geral'}
                pid = request('POST', '/produtos', product, 201)['dados']['id']
                request('GET', '/produtos')
                request('GET', f'/produtos/{pid}')
                request('GET', '/produtos/busca?q=Teste&preco_min=0&preco_max=100')
                request('PUT', f'/produtos/{pid}', {**product, 'preco': 30})
                user = {'nome': 'Cliente Teste', 'email': 'customer@example.test', 'senha': 'synthetic-pass'}
                uid = request('POST', '/usuarios', user, 201)['dados']['id']
                request('GET', '/usuarios')
                request('GET', f'/usuarios/{uid}')
                request('POST', '/login', {'email': user['email'], 'senha': user['senha']})
                order = request('POST', '/pedidos', {'usuario_id': uid, 'itens': [{'produto_id': pid, 'quantidade': 2}]}, 201)
                oid = order['dados']['pedido_id']
                assert order['dados']['total'] == 60
                request('GET', '/pedidos')
                request('GET', f'/pedidos/usuario/{uid}')
                request('PUT', f'/pedidos/{oid}/status', {'status': 'aprovado'})
                request('GET', '/relatorios/vendas')
                assert request('GET', f'/produtos/{pid}')['dados']['estoque'] == 8
                request('GET', '/produtos/999999', expected=404)
                request('POST', '/login', {'email': user['email'], 'senha': 'incorrect'}, expected=401)
                request('POST', '/admin/query', {'sql': 'SELECT 1 AS ok'} if args.baseline else {'operation': 'counts'}, record=False)
                request('DELETE', f'/produtos/{pid}')
                request('POST', '/admin/reset-db', {})
            else:
                login = request('POST', '/login', {'email': 'admin@example.test', 'password': 'synthetic-admin-pass'})
                if not args.baseline:
                    authorization = login['token']
                request('GET', '/health')
                uid = request('POST', '/users', {'name': 'Test User', 'email': 'user@example.test', 'password': 'synthetic-user-pass'}, 201)['id']
                cid = request('POST', '/categories', {'name': 'Work', 'description': 'Tasks', 'color': '#123456'}, 201)['id']
                task = {'title': 'Test task', 'description': 'Behavior', 'priority': 2, 'status': 'pending',
                        'user_id': uid, 'category_id': cid, 'due_date': '2000-01-01', 'tags': ['test', 'mvc']}
                tid = request('POST', '/tasks', task, 201)['id']
                request('GET', '/tasks')
                request('GET', f'/tasks/{tid}')
                request('PUT', f'/tasks/{tid}', {'title': 'Updated task', 'status': 'done'})
                request('GET', '/tasks/search?q=Updated&priority=2')
                request('GET', '/tasks/stats')
                request('GET', '/users')
                request('GET', f'/users/{uid}')
                request('GET', f'/users/{uid}/tasks')
                request('PUT', f'/users/{uid}', {'name': 'Updated User'})
                request('GET', '/reports/summary')
                request('GET', f'/reports/user/{uid}')
                request('GET', '/categories')
                request('PUT', f'/categories/{cid}', {'name': 'Updated Category'})
                request('GET', '/tasks/999999', expected=404)
                request('POST', '/login', {'email': 'user@example.test', 'password': 'incorrect'}, expected=401)
                request('DELETE', f'/categories/{cid}')
                assert request('GET', f'/tasks/{tid}')['category_id'] is None
                request('DELETE', f'/tasks/{tid}')
                request('DELETE', f'/users/{uid}')
            required = {(method, rule.rule) for rule in app.url_map.iter_rules() if rule.endpoint != 'static'
                        for method in rule.methods if method not in {'HEAD', 'OPTIONS'}}
            assert visited == required, f'Uncovered routes: {required - visited}'
            result = {'project': project, 'mode': 'baseline' if args.baseline else 'refactored',
                      'boot': 'real HTTP on loopback', 'contracts': len(visited), 'requests': records}
            evidence = ROOT / 'reports/evidence'
            if not args.baseline:
                baseline = json.loads((evidence / f'baseline-project-{args.project}.json').read_text(encoding='utf-8'))
                assert records == baseline['requests'], 'Public response regression: compare baseline/refactored traces'
            (evidence / f'{result["mode"]}-project-{args.project}.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        finally:
            os.chdir(ROOT)
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()
            if args.project == 3:
                with app.app_context():
                    db.session.remove()
                    db.engine.dispose()
            elif args.baseline:
                database.db_connection.close()
    print(f'PASS {project}: {len(visited)} contracts over real HTTP; {len(records)} characterized requests; mode={result["mode"]}')
    if not args.baseline:
        print('PASS normalized public responses match original; approved admin-query change validated separately')
