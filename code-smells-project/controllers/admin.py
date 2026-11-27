from flask import current_app
from errors import ApiError
from models import admin
from validators import object_body


def health():
    return {"status": "ok", "database": "connected", "counts": admin.counts(), "versao": "1.0.0", "ambiente": "producao"}


def reset():
    if not current_app.config["ENABLE_ADMIN_RESET"]:
        raise ApiError("Operação desabilitada", 403)
    admin.reset()
    return {"mensagem": "Banco de dados resetado", "sucesso": True}


def query(data):
    if not current_app.config["ENABLE_ADMIN_QUERY"]:
        raise ApiError("Operação desabilitada", 403)
    object_body(data)
    if set(data) != {"operation"} or data["operation"] != "counts":
        raise ApiError("Apenas a operação counts é permitida")
    return {"dados": [admin.counts()], "sucesso": True}
