from errors import ApiError
from models import users
from services import users as service
from validators import integer


def list_all():
    return {"dados": users.all_users(), "sucesso": True}


def get(user_id):
    integer(user_id, "Usuário ID", 1)
    result = users.find(user_id)
    if result is None:
        raise ApiError("Usuário não encontrado", 404)
    return {"dados": result, "sucesso": True}


def create(data):
    return {"dados": {"id": service.register(data)}, "sucesso": True}, 201


def login(data):
    return {"dados": service.login(data), "sucesso": True, "mensagem": "Login OK"}
