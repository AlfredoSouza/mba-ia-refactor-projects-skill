from contextlib import contextmanager
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


@contextmanager
def unit_of_work():
    try:
        yield
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
