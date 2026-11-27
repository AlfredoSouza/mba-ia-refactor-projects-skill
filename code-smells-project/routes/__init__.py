import hmac
from flask import Blueprint, request, current_app
from controllers import products, users, orders, admin
from errors import ApiError

api = Blueprint("api", __name__)


def body():
    return request.get_json(silent=True)


def admin_only(handler):
    def guarded(*args, **kwargs):
        expected = current_app.config.get("ADMIN_TOKEN")
        raw = request.headers.get("Authorization", "")
        supplied = raw[7:] if raw.startswith("Bearer ") else ""
        if not expected or not hmac.compare_digest(supplied.encode(), expected.encode()):
            raise ApiError("Credencial administrativa inválida", 401)
        return handler(*args, **kwargs)
    guarded.__name__ = handler.__name__
    return guarded


@api.get("/")
def index():
    return {"mensagem": "Bem-vindo à API da Loja", "versao": "1.0.0", "endpoints": {
        "produtos": "/produtos", "usuarios": "/usuarios", "pedidos": "/pedidos", "login": "/login",
        "relatorios": "/relatorios/vendas", "health": "/health"}}


@api.get("/health")
def health():
    return admin.health()


@api.get("/produtos")
def list_products():
    return products.list_all()


@api.get("/produtos/busca")
def search_products():
    return products.search(request.args)


@api.get("/produtos/<int:produto_id>")
def get_product(produto_id):
    return products.get(produto_id)


@api.post("/produtos")
def create_product():
    return products.create(body())


@api.put("/produtos/<int:produto_id>")
def update_product(produto_id):
    return products.update(produto_id, body())


@api.delete("/produtos/<int:produto_id>")
def delete_product(produto_id):
    return products.delete(produto_id)


@api.get("/usuarios")
def list_users():
    return users.list_all()


@api.get("/usuarios/<int:usuario_id>")
def get_user(usuario_id):
    return users.get(usuario_id)


@api.post("/usuarios")
def create_user():
    return users.create(body())


@api.post("/login")
def login():
    return users.login(body())


@api.post("/pedidos")
def create_order():
    return orders.create(body())


@api.get("/pedidos")
def list_orders():
    return orders.list_all()


@api.get("/pedidos/usuario/<int:usuario_id>")
def user_orders(usuario_id):
    return orders.list_all(usuario_id)


@api.put("/pedidos/<int:pedido_id>/status")
def update_status(pedido_id):
    return orders.update(pedido_id, body())


@api.get("/relatorios/vendas")
def report():
    return orders.report()


@api.post("/admin/reset-db")
@admin_only
def reset():
    return admin.reset()


@api.post("/admin/query")
@admin_only
def query():
    return admin.query(body())
