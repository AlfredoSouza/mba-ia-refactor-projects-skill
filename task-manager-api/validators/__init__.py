import re
from datetime import datetime
from errors import ApiError
from domain import (MIN_TITLE_LENGTH, MAX_TITLE_LENGTH, MIN_PASSWORD_LENGTH, DEFAULT_PRIORITY,
                    DEFAULT_COLOR, VALID_STATUSES, VALID_ROLES)


def object_body(data):
    if not isinstance(data, dict) or not data:
        raise ApiError("Dados inválidos")
    return data


def string(value, name, minimum=0, maximum=10000, nullable=False):
    if nullable and value is None:
        return value
    if not isinstance(value, str) or not minimum <= len(value) <= maximum or (minimum and not value.strip()):
        raise ApiError(name + " inválido")
    return value


def positive_id(value, name):
    if value is None:
        return None
    if type(value) is not int or not 1 <= value <= 9223372036854775807:
        raise ApiError(name + " inválido")
    return value


def task_input(data, partial=False):
    object_body(data)
    result = dict(data) if partial else {"description": "", "status": "pending", "priority": DEFAULT_PRIORITY,
                                        "user_id": None, "category_id": None, **data}
    allowed = {"title", "description", "status", "priority", "user_id", "category_id", "due_date", "tags"}
    result = {k: v for k, v in result.items() if k in allowed}
    if "title" in result or not partial:
        result["title"] = string(result.get("title"), "Título", MIN_TITLE_LENGTH, MAX_TITLE_LENGTH)
    if "description" in result:
        string(result["description"], "Descrição", nullable=True)
    if "status" in result and result["status"] not in VALID_STATUSES:
        raise ApiError("Status inválido")
    if "priority" in result and (type(result["priority"]) is not int or not 1 <= result["priority"] <= 5):
        raise ApiError("Prioridade deve ser entre 1 e 5")
    for key in ("user_id", "category_id"):
        if key in result:
            positive_id(result[key], key)
    if "due_date" in result:
        value = result["due_date"]
        if value is None or value == "":
            result["due_date"] = None
        else:
            string(value, "Data")
            try:
                result["due_date"] = datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ApiError("Formato de data inválido. Use YYYY-MM-DD") from None
    if "tags" in result:
        tags = result["tags"]
        if isinstance(tags, list):
            if not all(isinstance(tag, str) for tag in tags):
                raise ApiError("Tags inválidas")
            tags = ",".join(tags)
        result["tags"] = string(tags, "Tags", maximum=500, nullable=True)
    return result


def user_input(data, partial=False):
    object_body(data)
    result = {key: value for key, value in data.items() if key in ("name", "email", "password", "role", "active")}
    for key, maximum in (("name", 100), ("email", 150), ("password", 1024)):
        if key in result or not partial:
            minimum = MIN_PASSWORD_LENGTH if key == "password" else 1
            result[key] = string(result.get(key), key, minimum, maximum)
    if "email" in result and not re.fullmatch(r"[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+", result["email"]):
        raise ApiError("Email inválido")
    if "role" in result and result["role"] not in VALID_ROLES:
        raise ApiError("Role inválido")
    if "active" in result and type(result["active"]) is not bool:
        raise ApiError("Active inválido")
    return result


def category_input(data, partial=False):
    object_body(data)
    result = dict(data) if partial else {"description": "", "color": DEFAULT_COLOR, **data}
    result = {k: v for k, v in result.items() if k in ("name", "description", "color")}
    if "name" in result or not partial:
        result["name"] = string(result.get("name"), "Nome", 1, 100)
    if "description" in result:
        string(result["description"], "Descrição", maximum=300, nullable=True)
    if "color" in result and (not isinstance(result["color"], str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", result["color"])):
        raise ApiError("Cor inválida")
    return result


def query_integer(value, name):
    try:
        if not isinstance(value, str) or not value.isdecimal():
            raise ValueError
        return positive_id(int(value), name)
    except (ValueError, TypeError):
        raise ApiError(name + " inválido") from None
