from models import orders
from services import orders as service
from services.reports import sales
from validators import integer


def create(data):
    return {"dados": service.place(data), "sucesso": True, "mensagem": "Pedido criado com sucesso"}, 201


def list_all(user_id=None):
    if user_id is not None:
        integer(user_id, "Usuário ID", 1)
    return {"dados": orders.list_orders(user_id), "sucesso": True}


def update(order_id, data):
    service.change_status(order_id, data)
    return {"sucesso": True, "mensagem": "Status atualizado"}


def report():
    return {"dados": sales(), "sucesso": True}
