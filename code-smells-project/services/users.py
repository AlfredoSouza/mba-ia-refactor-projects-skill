from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
from errors import ApiError
from models import users
from validators import user, object_body, text


def register(data):
    data = user(data)
    with get_db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        if users.credentials(data["email"]):
            raise ApiError("Email já cadastrado", 409)
        return users.create(data, generate_password_hash(data["senha"], method="scrypt"))


def login(data):
    object_body(data)
    email, password = text(data.get("email"), "Email"), text(data.get("senha"), "Senha")
    row = users.credentials(email)
    if not row or not row["senha"].startswith("scrypt:") or not check_password_hash(row["senha"], password):
        raise ApiError("Email ou senha inválidos", 401)
    return {key: row[key] for key in ("id", "nome", "email", "tipo")}


def migrate_passwords():
    # Explicit command only. Back up an existing database before invoking.
    with get_db() as connection:
        rows = connection.execute("SELECT id,senha FROM usuarios").fetchall()
        updated = 0
        for row in rows:
            if not row["senha"].startswith("scrypt:"):
                connection.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (generate_password_hash(row["senha"], method="scrypt"), row["id"]))
                updated += 1
        return updated
