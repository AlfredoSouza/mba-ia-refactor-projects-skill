from database import get_db

COUNT_QUERIES = {
    "produtos": "SELECT COUNT(*) FROM produtos",
    "usuarios": "SELECT COUNT(*) FROM usuarios",
    "pedidos": "SELECT COUNT(*) FROM pedidos",
}


def counts():
    connection = get_db()
    return {name: connection.execute(statement).fetchone()[0] for name, statement in COUNT_QUERIES.items()}


def reset():
    with get_db() as connection:
        for statement in ("DELETE FROM itens_pedido", "DELETE FROM pedidos", "DELETE FROM produtos", "DELETE FROM usuarios"):
            connection.execute(statement)
