import os
from pathlib import Path


def settings():
    return {
        "DATABASE_PATH": os.environ.get("DATABASE_PATH", str(Path(__file__).parent / "loja.db")),
        "SECRET_KEY": os.environ.get("APP_SECRET_KEY"),
        "ADMIN_TOKEN": os.environ.get("ADMIN_TOKEN"),
        "ENABLE_ADMIN_RESET": os.environ.get("ENABLE_ADMIN_RESET") == "1",
        "ENABLE_ADMIN_QUERY": os.environ.get("ENABLE_ADMIN_QUERY") == "1",
        "DEBUG": False,
        "MAX_CONTENT_LENGTH": 32768,
    }
