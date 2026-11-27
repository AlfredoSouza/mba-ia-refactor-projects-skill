import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from app import create_app
from database import get_db, init_db
from models import orders
from services.reports import discount_for
from services.users import migrate_passwords


class StoreRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app({"TESTING": True, "DATABASE_PATH": str(Path(self.temp.name) / "test.db"),
                               "ADMIN_TOKEN": "synthetic-admin-token", "ENABLE_ADMIN_QUERY": True, "ENABLE_ADMIN_RESET": True})
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()
        self.user = self.client.post("/usuarios", json={"nome": "Test", "email": "test@example.test", "senha": "test-password"}).json["dados"]["id"]
        self.product = self.client.post("/produtos", json={"nome": "Produto", "preco": 10, "estoque": 5}).json["dados"]["id"]
        self.auth = {"Authorization": "Bearer synthetic-admin-token"}

    def tearDown(self):
        self.temp.cleanup()

    def order(self, quantity=1, product=None):
        return {"usuario_id": self.user, "itens": [{"produto_id": product or self.product, "quantidade": quantity}]}

    def counts(self):
        with self.app.app_context():
            db = get_db()
            return tuple(db.execute(sql).fetchone()[0] for sql in
                         ("SELECT COUNT(*) FROM pedidos", "SELECT COUNT(*) FROM itens_pedido", "SELECT estoque FROM produtos LIMIT 1"))

    def test_sql_injection_and_secret_projection(self):
        attack = "' OR 1=1 --"
        response = self.client.post("/login", json={"email": attack, "senha": attack})
        self.assertEqual(response.status_code, 401)
        response = self.client.post("/produtos", json={"nome": "D'Avila", "preco": 1, "estoque": 1})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get("/produtos/busca", query_string={"q": attack}).json["total"], 0)
        for path in ("/usuarios", f"/usuarios/{self.user}", "/health"):
            payload = json.dumps(self.client.get(path).json)
            for field in ('"senha"', '"secret_key"', '"db_path"'):
                self.assertNotIn(field, payload)
        self.assertFalse(self.app.debug)

    def test_salted_passwords_and_explicit_migration(self):
        self.client.post("/usuarios", json={"nome": "Other", "email": "other@example.test", "senha": "test-password"})
        with self.app.app_context():
            db = get_db()
            hashes = [row[0] for row in db.execute("SELECT senha FROM usuarios")]
            self.assertTrue(all(value.startswith("scrypt:") for value in hashes))
            self.assertNotEqual(*hashes)
            db.execute("UPDATE usuarios SET senha='legacy-pass' WHERE id=?", (self.user,))
            db.commit()
            self.assertEqual(migrate_passwords(), 1)
            self.assertEqual(migrate_passwords(), 0)
        self.assertEqual(self.client.post("/login", json={"email": "test@example.test", "senha": "legacy-pass"}).status_code, 200)

    def test_invalid_types_and_shared_product_validation(self):
        for data in (None, [], {"nome": 5, "preco": 1, "estoque": 1}, {"nome": "x", "preco": 1, "estoque": 1},
                     {"nome": "Valid", "preco": -1, "estoque": 1}, {"nome": "Valid", "preco": 1, "estoque": True}):
            for method, path in (("POST", "/produtos"), ("PUT", f"/produtos/{self.product}")):
                response = self.client.open(path, method=method, data=json.dumps(data), content_type="application/json")
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.put(f"/produtos/{self.product}", json={"categoria": "invalid"}).status_code, 400)
        self.assertEqual(self.client.put(f"/produtos/{self.product}", json={"nome": "Updated"}).status_code, 200)
        self.assertEqual(self.client.get("/produtos/busca?preco_min=abc").status_code, 400)
        self.assertEqual(self.client.get("/produtos/busca?preco_max=0").json["total"], 0)
        for value in (-1, 0, True, 1.5, "1", 10**100):
            self.assertEqual(self.client.post("/pedidos", json=self.order(value)).status_code, 400)
        self.assertEqual(self.counts(), (0, 0, 5))

    def test_duplicate_items_and_concurrent_stock(self):
        duplicated = {"usuario_id": self.user, "itens": [self.order(3)["itens"][0]] * 2}
        self.assertEqual(self.client.post("/pedidos", json=duplicated).status_code, 400)
        self.assertEqual(self.counts(), (0, 0, 5))
        def buy():
            with self.app.test_client() as client:
                return client.post("/pedidos", json=self.order(3)).status_code
        with ThreadPoolExecutor(max_workers=2) as executor:
            self.assertEqual(sorted(executor.map(lambda _: buy(), range(2))), [201, 400])
        self.assertEqual(self.counts(), (1, 1, 2))

    def test_rollback_after_second_item_and_recovery(self):
        second = self.client.post("/produtos", json={"nome": "Second", "preco": 3, "estoque": 5}).json["dados"]["id"]
        original = orders.add_item
        calls = []
        def fail_second(*args):
            calls.append(1)
            if len(calls) == 2:
                raise sqlite3.OperationalError("synthetic-sensitive-diagnostic")
            return original(*args)
        payload = {"usuario_id": self.user, "itens": [self.order()["itens"][0], self.order(product=second)["itens"][0]]}
        with patch("models.orders.add_item", side_effect=fail_second):
            response = self.client.post("/pedidos", json=payload)
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("synthetic-sensitive-diagnostic", response.text)
        self.assertEqual(self.counts(), (0, 0, 5))
        self.assertEqual(self.client.get(f"/produtos/{second}").json["dados"]["estoque"], 5)
        self.assertEqual(self.client.post("/pedidos", json=payload).status_code, 201)

    def test_admin_authorization_and_allowlist(self):
        for route in ("/admin/query", "/admin/reset-db"):
            self.assertEqual(self.client.post(route, json={}).status_code, 401)
            self.assertEqual(self.client.post(route, json={}, headers={"Authorization": "Bearer wrong"}).status_code, 401)
        self.assertEqual(self.client.post("/admin/query", json={"sql": "DROP TABLE usuarios"}, headers=self.auth).status_code, 400)
        self.assertEqual(self.client.post("/admin/query", json={"operation": "counts"}, headers=self.auth).status_code, 200)
        self.app.config["ENABLE_ADMIN_QUERY"] = False
        self.assertEqual(self.client.post("/admin/query", json={"operation": "counts"}, headers=self.auth).status_code, 403)
        self.app.config["ENABLE_ADMIN_RESET"] = False
        self.assertEqual(self.client.post("/admin/reset-db", json={}, headers=self.auth).status_code, 403)

    def test_constant_query_count_and_discount_boundaries(self):
        with self.app.app_context():
            db = get_db()
            selects = []
            db.set_trace_callback(lambda statement: selects.append(statement) if statement.lstrip().upper().startswith("SELECT") else None)
            orders.list_orders()
            first = len(selects)
            for _ in range(10):
                order = orders.create(db, self.user, 10)
                orders.add_item(db, order, self.product, 1, 10)
            db.commit()
            selects.clear()
            data = orders.list_orders()
            self.assertEqual(len(data), 10)
            self.assertEqual(len(selects), first)
            self.assertEqual(first, 1)
        expected = ((1000, 0), (1001, 20.02), (5000, 100), (5001, 250.05), (10000, 500), (10001, 1000.1))
        for revenue, discount in expected:
            self.assertAlmostEqual(discount_for(revenue), discount)

    def test_app_isolation_and_http_errors(self):
        other = create_app({"TESTING": True, "DATABASE_PATH": str(Path(self.temp.name) / "other.db")})
        with other.app_context():
            init_db()
            self.assertEqual(get_db().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0], 0)
        self.assertEqual(self.client.get("/unknown").status_code, 404)
        self.assertEqual(self.client.patch("/produtos").status_code, 405)
        self.assertEqual(self.client.put("/pedidos/999/status", json={"status": "aprovado"}).status_code, 404)
        self.assertEqual(self.client.post("/usuarios", json={"nome": "X", "email": "test@example.test", "senha": "test"}).status_code, 409)
