import math
import re
from errors import ApiError
from policies import PRODUCT_CATEGORIES, MIN_PRODUCT_NAME, MAX_PRODUCT_NAME


def object_body(data):
    if not isinstance(data, dict) or not data:
        raise ApiError("Dados inválidos")
    return data


def text(value, name, minimum=1, maximum=1024):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
        raise ApiError(name + " inválido")
    return value


def integer(value, name, minimum=0):
    if type(value) is not int or not minimum <= value <= 9223372036854775807:
        raise ApiError(name + " inválido")
    return value


def number(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ApiError(name + " inválido")
    return value


def product(data, existing=None):
    object_body(data)
    merged = {**(existing or {"descricao": "", "categoria": "geral"}), **data}
    result = {
        "nome": text(merged.get("nome"), "Nome", MIN_PRODUCT_NAME, MAX_PRODUCT_NAME),
        "descricao": merged.get("descricao", ""),
        "preco": number(merged.get("preco"), "Preço"),
        "estoque": integer(merged.get("estoque"), "Estoque"),
        "categoria": merged.get("categoria", "geral"),
    }
    if not isinstance(result["descricao"], str):
        raise ApiError("Descrição inválida")
    if result["categoria"] not in PRODUCT_CATEGORIES:
        raise ApiError("Categoria inválida")
    return result


def user(data):
    object_body(data)
    result = {field: text(data.get(field), field) for field in ("nome", "email", "senha")}
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", result["email"]):
        raise ApiError("Email inválido")
    return result


def price_filter(value):
    if value is None:
        return None
    try:
        return number(float(value), "Preço")
    except (ValueError, TypeError):
        raise ApiError("Preço inválido") from None
