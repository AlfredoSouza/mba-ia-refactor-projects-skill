import math
from database import get_db
from errors import ApiError
from models import products, users, orders
from policies import ORDER_STATUSES
from validators import object_body, integer


def place(data):
    object_body(data)
    user_id = integer(data.get("usuario_id"), "Usuario ID", 1)
    items = data.get("itens")
    if not isinstance(items, list) or not items:
        raise ApiError("Pedido deve ter pelo menos 1 item")
    quantities = {}
    for item in items:
        object_body(item)
        product_id = integer(item.get("produto_id"), "Produto ID", 1)
        quantity = integer(item.get("quantidade"), "Quantidade", 1)
        quantities[product_id] = integer(quantities.get(product_id, 0) + quantity, "Quantidade", 1)
    with get_db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        if not users.find(user_id):
            raise ApiError("Usuário não encontrado", 404)
        selected, total = {}, 0
        for product_id, quantity in quantities.items():
            product = products.find(product_id)
            if product is None:
                raise ApiError("Produto " + str(product_id) + " não encontrado")
            if product["estoque"] < quantity:
                raise ApiError("Estoque insuficiente para " + product["nome"])
            selected[product_id] = product
            total += product["preco"] * quantity
            if not math.isfinite(total):
                raise ApiError("Total inválido")
        order_id = orders.create(connection, user_id, total)
        for product_id, quantity in quantities.items():
            if not products.debit(connection, product_id, quantity):
                raise ApiError("Estoque insuficiente")
            orders.add_item(connection, order_id, product_id, quantity, selected[product_id]["preco"])
    return {"pedido_id": order_id, "total": total}


def change_status(order_id, data):
    integer(order_id, "Pedido ID", 1)
    object_body(data)
    status = data.get("status")
    if status not in ORDER_STATUSES:
        raise ApiError("Status inválido")
    if not orders.update_status(order_id, status):
        raise ApiError("Pedido não encontrado", 404)
