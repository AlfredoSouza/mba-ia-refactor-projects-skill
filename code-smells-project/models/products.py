from database import get_db


def find(product_id):
    row = get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def search(term="", category=None, minimum=None, maximum=None):
    conditions, values = ["1=1"], []
    if term:
        conditions.append("(nome LIKE ? OR descricao LIKE ?)")
        values.extend(("%" + term + "%", "%" + term + "%"))
    if category:
        conditions.append("categoria = ?")
        values.append(category)
    if minimum is not None:
        conditions.append("preco >= ?")
        values.append(minimum)
    if maximum is not None:
        conditions.append("preco <= ?")
        values.append(maximum)
    return [dict(row) for row in get_db().execute("SELECT * FROM produtos WHERE " + " AND ".join(conditions) + " ORDER BY id", values)]


def create(data):
    with get_db() as connection:
        result = connection.execute("INSERT INTO produtos(nome,descricao,preco,estoque,categoria) VALUES (:nome,:descricao,:preco,:estoque,:categoria)", data)
        return result.lastrowid


def update(product_id, data):
    with get_db() as connection:
        connection.execute("UPDATE produtos SET nome=:nome, descricao=:descricao, preco=:preco, estoque=:estoque, categoria=:categoria WHERE id=:product_id", {**data, "product_id": product_id})


def delete(product_id):
    with get_db() as connection:
        connection.execute("DELETE FROM produtos WHERE id = ?", (product_id,))


def debit(connection, product_id, quantity):
    return connection.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?", (quantity, product_id, quantity)).rowcount
