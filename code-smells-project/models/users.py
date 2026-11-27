from database import get_db

PUBLIC_COLUMNS = "id,nome,email,tipo,criado_em"


def all_users():
    return [dict(row) for row in get_db().execute("SELECT " + PUBLIC_COLUMNS + " FROM usuarios ORDER BY id")]


def find(user_id):
    row = get_db().execute("SELECT " + PUBLIC_COLUMNS + " FROM usuarios WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def credentials(email):
    return get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()


def create(data, password_hash):
    # Commit/rollback belongs to the registration service.
    return get_db().execute("INSERT INTO usuarios(nome,email,senha,tipo) VALUES (?,?,?,'cliente')", (data["nome"], data["email"], password_hash)).lastrowid
