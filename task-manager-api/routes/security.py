from flask import request, g, current_app
from errors import ApiError

PUBLIC_ENDPOINTS = {"index", "health", "users.login", "users.create_user"}


def authenticate_request():
    if request.method == "OPTIONS" or request.endpoint is None:
        return
    header = request.headers.get("Authorization", "")
    token = header[7:] if header.startswith("Bearer ") else ""
    if request.endpoint in PUBLIC_ENDPOINTS and not token:
        g.actor = None
        return
    if not token:
        raise ApiError("Autenticação necessária", 401)
    g.actor = current_app.extensions["auth_service"].authenticate(token)


def body():
    return request.get_json(silent=True)
