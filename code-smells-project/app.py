import os
import click
from flask import Flask
from flask_cors import CORS
from config import settings
from database import close_db, init_db
from errors import register_errors
from routes import api


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(settings())
    app.config.update(overrides or {})
    CORS(app)
    app.teardown_appcontext(close_db)
    app.register_blueprint(api)
    register_errors(app)

    @app.cli.command("init-db")
    def initialize():
        init_db()
        click.echo("Schema initialized; no seed inserted.")

    @app.cli.command("migrate-passwords")
    def migrate():
        from services.users import migrate_passwords
        click.echo(f"Migrated: {migrate_passwords()}")

    @app.cli.command("seed-demo")
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
    def seed(password):
        from seed import seed_demo
        seed_demo(password)
        click.echo("Demo data inserted.")

    return app


if __name__ == "__main__":
    create_app().run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")), debug=False)
