import os


def settings():
    return {"SQLALCHEMY_DATABASE_URI": os.environ.get("DATABASE_URL", "sqlite:///tasks.db"),
            "SQLALCHEMY_TRACK_MODIFICATIONS": False, "SECRET_KEY": os.environ.get("APP_SECRET_KEY"),
            "TOKEN_MAX_AGE": int(os.environ.get("TOKEN_MAX_AGE", "3600")),
            "DEBUG": False, "MAX_CONTENT_LENGTH": 32768}
