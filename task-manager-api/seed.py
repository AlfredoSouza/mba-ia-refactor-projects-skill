"""Explicit non-destructive demo seed with a prompted password."""
import getpass
from app import create_app
from database import db, unit_of_work
from models import User, Task, Category


def seed_data(app, password):
    if not isinstance(password, str) or len(password) < 4:
        raise ValueError("Demo password must contain at least four characters")
    with app.app_context():
        db.create_all()
        if db.session.scalar(db.select(db.func.count()).select_from(User)):
            raise ValueError("Demo seed requires an empty database")
        with unit_of_work():
            user = User(name="Demo User", email="demo@example.test", role="user")
            user.set_password(password)
            category = Category(name="Demo", description="Synthetic demo data")
            db.session.add_all([user, category])
            db.session.flush()
            db.session.add(Task(title="Example task", user_id=user.id, category_id=category.id))


if __name__ == "__main__":
    seed_data(create_app(), getpass.getpass("Demo password: "))
    print("Demo data inserted; existing databases are never erased.")
