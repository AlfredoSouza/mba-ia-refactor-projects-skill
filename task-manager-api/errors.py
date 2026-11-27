from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError
from database import db


class ApiError(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status


def register_errors(app):
    @app.errorhandler(ApiError)
    def expected(error):
        db.session.rollback()
        return {"error": error.message}, error.status

    @app.errorhandler(HTTPException)
    def http_error(error):
        db.session.rollback()
        return {"error": error.description}, error.code

    @app.errorhandler(IntegrityError)
    def conflict(error):
        db.session.rollback()
        return {"error": "Conflito de dados"}, 409

    @app.errorhandler(Exception)
    def unexpected(error):
        db.session.rollback()
        app.logger.error("Request failed: %s", type(error).__name__)
        return {"error": "Erro interno"}, 500
