import sqlite3
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status


def register_errors(app):
    @app.errorhandler(ApiError)
    def domain_error(error):
        return {"erro": error.message, "sucesso": False}, error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        return {"erro": error.description, "sucesso": False}, error.code

    @app.errorhandler(sqlite3.IntegrityError)
    def conflict(error):
        return {"erro": "Conflito de dados", "sucesso": False}, 409

    @app.errorhandler(Exception)
    def unexpected(error):
        # Class only: SQL diagnostics can contain sensitive input.
        app.logger.error("Request failed: %s", type(error).__name__)
        return {"erro": "Erro interno", "sucesso": False}, 500
