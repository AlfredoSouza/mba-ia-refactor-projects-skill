from sqlalchemy import func, update
from database import db, unit_of_work
from errors import ApiError
from models.category import Category
from models.task import Task
from services.auth import require_role
from validators import category_input, positive_id


def list_categories():
    statement = db.select(Category, func.count(Task.id)).outerjoin(Task, Task.category_id == Category.id).group_by(Category.id).order_by(Category.id)
    return [{**category.to_dict(), "task_count": count} for category, count in db.session.execute(statement)]


def find(category_id):
    positive_id(category_id, "Category ID")
    category = db.session.get(Category, category_id)
    if category is None:
        raise ApiError("Categoria não encontrada", 404)
    return category


def save(actor, data, category_id=None):
    require_role(actor, "admin", "manager")
    values = category_input(data, partial=category_id is not None)
    category = find(category_id) if category_id is not None else Category()
    with unit_of_work():
        for key, value in values.items():
            setattr(category, key, value)
        db.session.add(category)
    return category


def delete(actor, category_id):
    require_role(actor, "admin", "manager")
    category = find(category_id)
    with unit_of_work():
        db.session.execute(update(Task).where(Task.category_id == category_id).values(category_id=None))
        db.session.delete(category)
