import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
import warnings
from unittest.mock import patch
from sqlalchemy import event
from app import create_app
from database import db
from domain import utc_now
from models import User, Task, Category


class TaskRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app({"TESTING": True, "SECRET_KEY": "synthetic-signing-key-only-for-tests",
                               "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (Path(self.temp.name) / "test.db").as_posix()})
        self.client = self.app.test_client()
        self.ids, self.headers = {}, {}
        with self.app.app_context():
            db.create_all()
            for name, role in (("admin", "admin"), ("manager", "manager"), ("user", "user"), ("other", "user")):
                user = User(name=name, email=name + "@example.test", role=role)
                user.set_password("synthetic-pass")
                db.session.add(user)
                db.session.flush()
                self.ids[name] = user.id
                token = self.app.extensions["auth_service"].serializer.dumps({"uid": user.id, "stamp": user.authentication_stamp()})
                self.headers[name] = {"Authorization": "Bearer " + token}
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()
        self.temp.cleanup()

    def call(self, method, path, data=None, actor="admin", expected=200):
        response = self.client.open(path, method=method,
                                    data=json.dumps(data) if data is not None else None,
                                    content_type="application/json",
                                    headers=self.headers[actor] if actor else {})
        self.assertEqual(response.status_code, expected, f"{method} {path}: {response.text}")
        return response.json

    def task(self, actor="user", **extra):
        return self.call("POST", "/tasks", {"title": "Test task", **extra}, actor, 201)

    def test_authentication_required_on_every_protected_contract(self):
        public = {"index", "health", "users.login", "users.create_user", "static"}
        for rule in self.app.url_map.iter_rules():
            if rule.endpoint in public:
                continue
            path = re.sub(r"<int:[^>]+>", "1", rule.rule)
            for method in rule.methods - {"HEAD", "OPTIONS"}:
                self.call(method, path, actor=None, expected=401)
        self.assertEqual(self.client.get("/tasks", headers={"Authorization": "Bearer fake-jwt-token-1"}).status_code, 401)

    def test_ownership_filters_and_role_boundaries(self):
        first = self.task()
        second = self.task("other")
        data = self.call("GET", "/tasks", actor="user")
        self.assertEqual([item["id"] for item in data], [first["id"]])
        self.assertEqual(len(self.call("GET", "/tasks/search", actor="user")), 1)
        self.assertEqual(self.call("GET", "/tasks/stats", actor="user")["total"], 1)
        for method in ("GET", "PUT", "DELETE"):
            self.call(method, f"/tasks/{second['id']}", {"title": "Changed"} if method == "PUT" else None, "user", 403)
        self.call("POST", "/tasks", {"title": "Wrong owner", "user_id": self.ids["other"]}, "user", 403)
        self.call("PUT", f"/users/{self.ids['user']}", {"role": "admin"}, "user", 403)
        self.call("PUT", f"/users/{self.ids['user']}", {"active": False}, "user", 403)
        self.call("DELETE", f"/users/{self.ids['other']}", actor="manager", expected=403)
        self.call("GET", "/reports/summary", actor="user", expected=403)
        self.call("GET", "/reports/summary", actor="manager")
        self.call("POST", "/categories", {"name": "Work"}, "user", 403)
        self.call("POST", "/categories", {"name": "Work"}, "manager", 201)
        self.call("POST", "/users", {"name": "Escalation", "email": "e@example.test", "password": "pass", "role": "admin"}, None, 403)

    def test_token_expiry_tamper_password_revocation_and_disabled_user(self):
        token = self.headers["user"]["Authorization"][7:]
        self.assertEqual(self.client.get("/tasks", headers={"Authorization": "Bearer " + token + "x"}).status_code, 401)
        with patch("itsdangerous.timed.TimestampSigner.get_timestamp", return_value=1):
            auth = self.app.extensions["auth_service"]
            expired = auth.serializer.dumps({"uid": self.ids["user"], "stamp": "unused"})
        self.assertEqual(self.client.get("/tasks", headers={"Authorization": "Bearer " + expired}).status_code, 401)
        self.call("PUT", f"/users/{self.ids['user']}", {"password": "new-password"}, "user")
        self.call("GET", "/tasks", actor="user", expected=401)
        self.call("PUT", f"/users/{self.ids['other']}", {"active": False})
        self.call("GET", "/tasks", actor="other", expected=403)

    def test_md5_transition_and_no_hash_in_responses(self):
        legacy = hashlib.md5(b"legacy-pass", usedforsecurity=False).hexdigest()
        with self.app.app_context():
            user = db.session.get(User, self.ids["user"])
            user.password = legacy
            db.session.commit()
        self.call("POST", "/login", {"email": "user@example.test", "password": "wrong"}, None, 401)
        with self.app.app_context():
            self.assertEqual(db.session.get(User, self.ids["user"]).password, legacy)
        result = self.call("POST", "/login", {"email": "user@example.test", "password": "legacy-pass"}, None)
        self.assertNotIn("password", result["user"])
        self.assertFalse(result["token"].startswith("fake"))
        with self.app.app_context():
            self.assertTrue(db.session.get(User, self.ids["user"]).password.startswith("scrypt:"))
            hashes = [u.password for u in db.session.scalars(db.select(User))]
            self.assertEqual(len(set(hashes)), 4)
        for path in ("/users", f"/users/{self.ids['user']}"):
            self.assertNotIn('"password"', json.dumps(self.call("GET", path)))

    def test_types_enums_limits_and_dates(self):
        bad = ([], {"title": 8}, {"title": "ab"}, {"title": "x"*201}, {"title": "Good", "priority": True},
               {"title": "Good", "priority": "1"}, {"title": "Good", "priority": 0},
               {"title": "Good", "status": "unknown"}, {"title": "Good", "user_id": "1"},
               {"title": "Good", "due_date": "not-date"}, {"title": "Good", "tags": [1]},
               {"title": "Good", "user_id": 10**100})
        for data in bad:
            self.call("POST", "/tasks", data, expected=400)
        self.assertEqual(self.client.post("/tasks", data="null", content_type="application/json", headers=self.headers["admin"]).status_code, 400)
        task = self.task()
        for field, value in (("title", 2), ("priority", 6), ("tags", {})):
            self.call("PUT", f"/tasks/{task['id']}", {field: value}, "user", 400)
        for query in ("priority=abc", "priority=6", "user_id=x", "status=unknown"):
            self.call("GET", "/tasks/search?" + query, expected=400)
        category = self.call("POST", "/categories", {"name": "Test"}, expected=201)
        self.assertEqual(self.client.put(f"/categories/{category['id']}", data="null", content_type="application/json", headers=self.headers["admin"]).status_code, 400)
        self.call("PUT", f"/categories/{category['id']}", {"color": "red"}, expected=400)
        self.assertEqual(self.task(title="abc", priority=1)["priority"], 1)
        self.assertEqual(self.task(title="x"*200, priority=5)["priority"], 5)

    def test_overdue_consistency_without_deprecated_calls(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            task = self.task(due_date="2000-01-01")
            detail = self.call("GET", f"/tasks/{task['id']}", actor="user")
            self.assertTrue(detail["overdue"])
            self.assertTrue(self.call("GET", "/tasks", actor="user")[0]["overdue"])
            self.assertTrue(self.call("GET", f"/users/{self.ids['user']}/tasks", actor="user")[0]["overdue"])
            self.assertEqual(self.call("GET", f"/reports/user/{self.ids['user']}", actor="user")["statistics"]["overdue"], 1)
            for status in ("done", "cancelled"):
                self.call("PUT", f"/tasks/{task['id']}", {"status": status}, "user")
                self.assertFalse(self.call("GET", f"/tasks/{task['id']}", actor="user")["overdue"])
        self.assertIsNone(utc_now().tzinfo)

    def test_sql_failure_rolls_back_multi_entity_delete(self):
        task = self.task()
        def fail_delete(connection, cursor, statement, parameters, context, executemany):
            if statement.lstrip().upper().startswith("DELETE FROM USERS"):
                raise RuntimeError("synthetic-sensitive-detail")
        with self.app.app_context():
            engine = db.engine
            event.listen(engine, "before_cursor_execute", fail_delete)
        try:
            result = self.call("DELETE", f"/users/{self.ids['user']}", expected=500)
            self.assertNotIn("synthetic-sensitive-detail", json.dumps(result))
        finally:
            event.remove(engine, "before_cursor_execute", fail_delete)
        self.call("GET", f"/tasks/{task['id']}", actor="user")
        self.call("GET", f"/users/{self.ids['user']}")
        self.call("DELETE", f"/users/{self.ids['user']}")
        self.call("GET", f"/tasks/{task['id']}", expected=404)

    def test_query_counts_remain_constant(self):
        self.task()
        measured = []
        def track(connection, cursor, statement, parameters, context, executemany):
            if statement.lstrip().upper().startswith("SELECT"):
                measured.append(statement)
        with self.app.app_context():
            engine = db.engine
        event.listen(engine, "before_cursor_execute", track)
        try:
            paths = ("/tasks", "/users", "/categories", "/reports/summary")
            before = {}
            for path in paths:
                measured.clear()
                self.call("GET", path)
                before[path] = len(measured)
            with self.app.app_context():
                for index in range(12):
                    category = Category(name=f"Category {index}")
                    db.session.add(category)
                    db.session.flush()
                    db.session.add(Task(title=f"Task {index}", user_id=self.ids["user"], category_id=category.id))
                db.session.commit()
            for path in paths:
                measured.clear()
                self.call("GET", path)
                self.assertEqual(len(measured), before[path], path)
            self.assertEqual(before, {"/tasks": 2, "/users": 2, "/categories": 2, "/reports/summary": 4})
        finally:
            event.remove(engine, "before_cursor_execute", track)

    def test_factory_isolation_errors_and_fake_notifications(self):
        with self.assertRaises(RuntimeError):
            create_app({"SECRET_KEY": ""})
        other = create_app({"SECRET_KEY": "other-test-secret", "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
        with other.app_context():
            db.create_all()
            self.assertEqual(db.session.scalar(db.select(db.func.count()).select_from(User)), 0)
            db.session.remove()
            db.engine.dispose()
        self.call("GET", "/unknown", actor=None, expected=404)
        self.call("PATCH", "/tasks", expected=405)
        from services.notification_service import NotificationService
        from types import SimpleNamespace
        sent = []
        transport = SimpleNamespace(send=lambda *message: sent.append(message) or True)
        notification = NotificationService(transport, max_history=1)
        user = SimpleNamespace(id=1, name="Test", email="test@example.test")
        task = SimpleNamespace(id=1, title="Test", due_date=None)
        notification.notify_task_assigned(user, task)
        notification.notify_task_assigned(user, task)
        self.assertEqual(len(sent), 2)
        self.assertEqual(len(notification.get_notifications(1)), 1)
