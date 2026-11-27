from database import get_db


def create(connection, user_id, total):
    return connection.execute("INSERT INTO pedidos(usuario_id,status,total) VALUES (?,'pendente',?)", (user_id, total)).lastrowid


def add_item(connection, order_id, product_id, quantity, price):
    connection.execute("INSERT INTO itens_pedido(pedido_id,produto_id,quantidade,preco_unitario) VALUES (?,?,?,?)", (order_id, product_id, quantity, price))


def list_orders(user_id=None):
    condition = " WHERE p.usuario_id = ?" if user_id is not None else ""
    values = (user_id,) if user_id is not None else ()
    rows = get_db().execute(
        "SELECT p.*, i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario, "
        "pr.nome AS produto_nome FROM pedidos p LEFT JOIN itens_pedido i ON i.pedido_id=p.id "
        "LEFT JOIN produtos pr ON pr.id=i.produto_id" + condition + " ORDER BY p.id,i.id", values)
    result = {}
    for row in rows:
        order = result.setdefault(row["id"], {key: row[key] for key in ("id", "usuario_id", "status", "total", "criado_em")})
        order.setdefault("itens", [])
        if row["item_id"] is not None:
            order["itens"].append({"produto_id": row["produto_id"], "produto_nome": row["produto_nome"] or "Desconhecido", "quantidade": row["quantidade"], "preco_unitario": row["preco_unitario"]})
    return list(result.values())


def update_status(order_id, status):
    with get_db() as connection:
        return connection.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, order_id)).rowcount


def summary():
    return get_db().execute("""SELECT COUNT(*) AS total, COALESCE(SUM(total),0) AS revenue,
        COALESCE(SUM(status='pendente'),0) AS pending, COALESCE(SUM(status='aprovado'),0) AS approved,
        COALESCE(SUM(status='cancelado'),0) AS cancelled FROM pedidos""").fetchone()
