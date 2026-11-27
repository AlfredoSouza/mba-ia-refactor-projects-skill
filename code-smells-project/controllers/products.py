from errors import ApiError
from models import products
from validators import product, price_filter, integer


def get(product_id):
    integer(product_id, "Produto ID", 1)
    result = products.find(product_id)
    if result is None:
        raise ApiError("Produto não encontrado", 404)
    return {"dados": result, "sucesso": True}


def list_all():
    return {"dados": products.search(), "sucesso": True}


def search(args):
    result = products.search(args.get("q", ""), args.get("categoria"), price_filter(args.get("preco_min")), price_filter(args.get("preco_max")))
    return {"dados": result, "total": len(result), "sucesso": True}


def create(data):
    product_id = products.create(product(data))
    return {"dados": {"id": product_id}, "sucesso": True, "mensagem": "Produto criado"}, 201


def update(product_id, data):
    existing = get(product_id)["dados"]
    products.update(product_id, product(data, existing))
    return {"sucesso": True, "mensagem": "Produto atualizado"}


def delete(product_id):
    get(product_id)
    products.delete(product_id)
    return {"sucesso": True, "mensagem": "Produto deletado"}
