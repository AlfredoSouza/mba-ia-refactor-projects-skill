import os
from datetime import datetime
import click
from flask import Flask
from flask_cors import CORS
from config import settings
from database import db, unit_of_work
from errors import register_errors
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
from routes.security import authenticate_request
from services.auth import AuthService


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(settings())
    app.config.update(overrides or {})
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("APP_SECRET_KEY is required")
    if app.config["TOKEN_MAX_AGE"] <= 0:
        raise RuntimeError("TOKEN_MAX_AGE must be positive")
    db.init_app(app)
    CORS(app)
    app.extensions["auth_service"] = AuthService(app.config["SECRET_KEY"], app.config["TOKEN_MAX_AGE"])
    app.before_request(authenticate_request)
    for blueprint in (task_bp, user_bp, report_bp):
        app.register_blueprint(blueprint)
    register_errors(app)

    @app.get("/health")
    def health():
        return {"status": "ok", "timestamp": str(datetime.now())}

    @app.get("/")
    def index():
        return {"message": "Task Manager API", "version": "1.0"}

    @app.cli.command("init-db")
    def initialize():
        db.create_all()
        click.echo("Schema initialized; no seed inserted.")

    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.option("--name", prompt=True)
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
    def create_admin(email, name, password):
        from models.user import User
        from validators import user_input
        data = user_input({"email": email, "name": name, "password": password})
        if db.session.scalar(db.select(User).where(User.email == email)):
            raise click.ClickException("Email already registered")
        with unit_of_work():
            user = User(name=data["name"], email=data["email"], role="admin")
            user.set_password(data["password"])
            db.session.add(user)
        click.echo("Administrator created.")

    return app


if __name__ == "__main__":
    create_app().run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")), debug=False)
